"""Shared SOP evidence checks for the CLI and MCP."""

import json
import os
import re
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STATUS_FILE = ".red-chamber-sop.json"
PHASES = {
    "phase1": ("需求分析", "林黛玉", True),
    "phase2": ("UI/UX 设计", "惜春", False),
    "phase3": ("AI 设计", "妙玉", False),
    "phase4": ("ML 建模", "香菱", False),
    "phase5": ("架构设计", "贾宝玉", True),
    "phase6": ("编码实现", "薛宝钗", True),
    "phase7": ("测试验证", "紫鹃", True),
    "phase8": ("部署", "探春", False),
    "phase9": ("交付总结", "王熙凤", True),
}
PREREQUISITES = {
    "phase1": (),
    "phase2": ("phase1",),
    "phase3": ("phase1",),
    "phase4": ("phase1",),
    "phase5": ("phase1",),
    "phase6": ("phase1", "phase5"),
    "phase7": ("phase1", "phase5", "phase6"),
    "phase8": ("phase1", "phase5", "phase6", "phase7"),
    "phase9": ("phase1", "phase5", "phase6", "phase7"),
}
LEARNING_FILES = {
    "success": ("successful_patterns.md", "成功模式"),
    "bad_cases": ("bad_cases.md", "踩坑记录"),
    "evolution": ("evolution_log.md", "进化规约"),
}
DOC_EXTENSIONS = {".md", ".txt", ".docx"}
CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".java", ".html",
    ".css", ".vue", ".svelte",
}


def project_root(target_dir=None):
    configured = os.environ.get("RED_CHAMBER_PROJECT_DIR")
    root = Path(target_dir or configured or PLUGIN_ROOT).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"项目目录不存在或不是目录：{root}")
    return root


def initialize_learnings(root):
    folder = root / "learnings"
    folder.mkdir(exist_ok=True)
    for name, title in LEARNING_FILES.values():
        try:
            with (folder / name).open("x", encoding="utf-8") as file:
                file.write(f"# {title}\n")
        except FileExistsError:
            continue
    return folder


def _documents(root):
    folders = (root, root / "docs")
    return [
        file
        for folder in folders if folder.is_dir()
        for file in folder.iterdir()
        if file.is_file() and file.suffix.lower() in DOC_EXTENSIONS
    ]


def _has_code(root):
    paths = ("src", "app", "lib", "components", "pages", "api", "services", "utils")
    return any(file.is_file() and file.suffix.lower() in CODE_EXTENSIONS for file in root.iterdir()) or any(
        file.is_file() and file.suffix.lower() in CODE_EXTENSIONS
        for directory in paths
        for file in (root / directory).rglob("*")
    )


def _read_acceptance(root):
    record = root / STATUS_FILE
    if not record.exists():
        return {}
    try:
        data = json.loads(record.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"无法读取 {STATUS_FILE}：{error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{STATUS_FILE} 必须是 JSON 对象")
    return data


def _acceptance_status(root, data, phase_id):
    if phase_id not in data:
        return "pending", f"待验收 · 缺少 {STATUS_FILE} 中的 {phase_id} 结论"
    record = data[phase_id]
    if not isinstance(record, dict) or record.get("status") not in ("pass", "fail"):
        return "pending", f"结论无效 · {phase_id} 的 status 须为 pass 或 fail"
    evidence = record.get("evidence")
    if record["status"] == "fail":
        detail = f" · {evidence}" if isinstance(evidence, str) and evidence else ""
        return "fail", f"未通过{detail}"
    if isinstance(evidence, str) and evidence and not Path(evidence).is_absolute():
        path = (root / evidence).resolve()
        if path.is_relative_to(root) and path.is_file() and path.stat().st_size:
            return "pass", f"验收通过 · {evidence}"
    return "pending", "待验收 · 缺少非空的项目内验收报告"


def inspect_phases(root):
    docs = _documents(root)
    prd = any(
        re.search(r"prd|需求文档|需求分析|产品需求", file.name, re.IGNORECASE)
        for file in docs
    )
    architecture = any(
        re.search(r"架构|architecture|^arch[._-]|^design[._-]|设计文档", file.name, re.IGNORECASE)
        for file in docs
    )
    statuses = {phase_id: ("optional", "可选，按任务范围确认") for phase_id in PHASES}
    artifacts = {
        "phase1": (prd, "PRD 或需求文档"),
        "phase5": (architecture, "架构设计文档"),
        "phase6": (_has_code(root), "代码文件"),
    }
    for phase_id, (found, label) in artifacts.items():
        statuses[phase_id] = ("found", f"已发现{label}") if found else ("pending", f"缺少{label}")

    acceptance = _read_acceptance(root)
    statuses["phase7"] = _acceptance_status(root, acceptance, "phase7")
    statuses["phase9"] = _acceptance_status(root, acceptance, "phase9")
    if statuses["phase7"][0] != "pass" and statuses["phase9"][0] == "pass":
        statuses["phase9"] = ("pending", "待验收 · QA 尚未通过")
    return statuses


def next_phase(statuses):
    return next(
        (phase_id for phase_id, (_, _, required) in PHASES.items()
         if required and statuses[phase_id][0] not in ("found", "pass")),
        None,
    )


def prerequisites_missing(statuses, phase_id):
    return [
        f"{PHASES[required][0]}：{statuses[required][1]}"
        for required in PREREQUISITES[phase_id]
        if statuses[required][0] not in ("found", "pass")
    ]


def format_status(root, statuses):
    lines = [
        "📋 SOP 阶段状态", f"📁 项目: {root}", "",
        "阶段 | 角色 | 状态 | 必需",
        "--- | --- | --- | ---",
    ]
    for phase_id, (label, role, required) in PHASES.items():
        lines.append(f"{label} | {role} | {statuses[phase_id][1]} | {'是' if required else '否'}")
    return "\n".join(lines)


def format_next(statuses):
    phase_id = next_phase(statuses)
    if phase_id is None:
        return "✅ 必需产物已找到，QA 与交付均有通过记录"
    label, role, _ = PHASES[phase_id]
    return f"👉 下一阶段: {label} ({role}) · {statuses[phase_id][1]}"
