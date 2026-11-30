#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==1.30.0"]
# ///
"""Regression tests through the public CLI and MCP stdio entry points."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/dream-team-workflow"
sys.path.insert(0, str(SKILL / "scripts"))
from route_workflow import WORKFLOW_NAMES, WorkflowType, route_workflow

CLI = ROOT / "scripts/check_sop_phase.py"


class MCPIntegrationTest(unittest.IsolatedAsyncioTestCase):
    async def test_manifest_and_public_tools(self):
        manifest = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest["mcpServers"]), {"redchamber-swarm"})
        command = manifest["mcpServers"]["redchamber-swarm"]

        with tempfile.TemporaryDirectory(prefix="red chamber project ") as directory:
            project = Path(directory)
            server = StdioServerParameters(
                command=command["command"],
                args=command["args"],
                cwd=str((ROOT / command["cwd"]).resolve()),
                env={"PYTHONUTF8": "1", "RED_CHAMBER_PROJECT_DIR": directory},
            )
            async with stdio_client(server) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertEqual(
                        {tool.name for tool in tools.tools},
                        {"workflow_route", "sop_phase_check", "learnings_search",
                         "team_role_info", "spring_ai_guide"},
                    )
                    await self.check_routes(session)
                    await self.check_sop(session, project)
                    await self.check_learnings(session, project)
                    role = await self.call(session, "team_role_info", {"role_name": "紫鹃"})
                    self.assertIn("QA 工程师", role)
                    guide = await self.call(session, "spring_ai_guide", {"topic": "架构设计"})
                    for starter in ("model-openai", "vector-store-pgvector", "mcp-client"):
                        self.assertIn(f"spring-ai-starter-{starter}", guide)

    async def test_absolute_script_path_from_another_directory(self):
        with tempfile.TemporaryDirectory(prefix="red chamber client ") as directory:
            server = StdioServerParameters(
                command="uv",
                args=["run", "--no-project", "--script", str(ROOT / "mcp_server/server.py")],
                cwd=directory,
            )
            async with stdio_client(server) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    self.assertEqual(len((await session.list_tools()).tools), 5)

    async def call(self, session, tool, arguments):
        result = await session.call_tool(tool, arguments)
        self.assertFalse(result.isError, result)
        return result.content[0].text

    async def check_routes(self, session):
        cases = json.loads((SKILL / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        for case in cases:
            with self.subTest(case=case["id"]):
                prompt = case["prompt"]
                recommendation = await self.call(session, "workflow_route", {"requirement": prompt})
                route = route_workflow(prompt)[0]
                self.assertEqual(recommendation.splitlines()[0], WORKFLOW_NAMES[route])
        prompt = "帮我用 Spring AI 实现 ChatClient"
        recommendation = await self.call(session, "workflow_route", {"requirement": prompt})
        self.assertTrue(recommendation.startswith(WORKFLOW_NAMES[WorkflowType.STANDARD]))

    def cli(self, project, *args):
        return subprocess.run(
            [sys.executable, str(CLI), "--target-dir", str(project), *args],
            capture_output=True, cwd=project, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )

    async def check_sop(self, session, project):
        (project / "docs").mkdir()
        (project / "docs/PRD.docx").touch()
        (project / "docs/architecture.md").touch()
        (project / "src").mkdir()
        (project / "app").mkdir()
        (project / "app/main.py").touch()
        (project / "tests").mkdir()
        self.cli(project, "--init-learnings").check_returncode()
        report = await self.call(session, "sop_phase_check", {"target_dir": str(project)})
        listed = self.cli(project, "--list")
        listed.check_returncode()
        self.assertIn(listed.stdout.strip(), report)
        self.assertIn("已发现架构设计文档", report)
        self.assertIn("已发现代码文件", report)
        self.assertIn("下一阶段: 测试验证", report)
        self.assertNotIn("验收通过", report)
        self.assertEqual(self.cli(project, "--phase", "phase8").returncode, 1)

        acceptance = project / ".red-chamber-sop.json"
        qa_report = project / "docs/qa.md"
        qa_report.write_text("QA evidence", encoding="utf-8")
        (project / "docs/ship.md").write_text("Delivery evidence", encoding="utf-8")
        statuses = {
            "phase7": {"status": "fail", "evidence": "docs/qa.md"},
            "phase9": {"status": "pass", "evidence": "docs/ship.md"},
        }
        acceptance.write_text(json.dumps(statuses), encoding="utf-8")
        failed = await self.call(session, "sop_phase_check", {})
        self.assertIn("未通过", failed)
        self.assertIn("QA 尚未通过", failed)
        for phase in ("phase8", "phase9"):
            self.assertEqual(self.cli(project, "--phase", phase).returncode, 1)

        statuses["phase7"]["status"] = "pass"
        acceptance.write_text(json.dumps(statuses), encoding="utf-8")
        passed = await self.call(session, "sop_phase_check", {})
        self.assertIn("QA 与交付均有通过记录", passed)
        self.cli(project, "--phase", "phase8").check_returncode()

        qa_report.write_text("", encoding="utf-8")
        self.assertEqual(self.cli(project, "--phase", "phase8").returncode, 1)

    async def check_learnings(self, session, project):
        library = project / "learnings/successful_patterns.md"
        library.write_text("### SP-001\n- 经验检索回归样本", encoding="utf-8")
        self.cli(project, "--init-learnings").check_returncode()
        for target in ({}, {"target_dir": str(project)}):
            hit = await self.call(session, "learnings_search", {"query": "回归样本", **target})
            self.assertIn("SP-001", hit)
        with tempfile.TemporaryDirectory() as other:
            miss = await self.call(session, "learnings_search", {"query": "回归样本", "target_dir": other})
            self.assertIn("经验库暂无记录", miss)


if __name__ == "__main__":
    unittest.main()
