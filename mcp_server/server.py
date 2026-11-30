#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==1.30.0"]
# ///
"""RedChamber-Swarm MCP server (stdio)."""

import re
import sys
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "skills" / "dream-team-workflow" / "scripts"))
from mcp_server.sop import LEARNING_FILES, format_next, format_status, inspect_phases, project_root
from route_workflow import WORKFLOW_NAMES, route_workflow

mcp = FastMCP("红楼智数专家团")


@mcp.tool()
def sop_phase_check(target_dir: Optional[str] = None) -> str:
    """检查项目的 SOP 产物和验收状态。

    Args:
        target_dir: 项目目录。可省略并使用 RED_CHAMBER_PROJECT_DIR 或插件目录。
    """
    try:
        root = project_root(target_dir)
        statuses = inspect_phases(root)
        return f"{format_status(root, statuses)}\n\n{format_next(statuses)}"
    except (OSError, ValueError) as error:
        return f"❌ {error}"


# ──────────────────────────────────────────────
# 工具 2: 学习库检索
# ──────────────────────────────────────────────

@mcp.tool()
def learnings_search(query: str, category: str = "all", target_dir: Optional[str] = None) -> str:
    """检索自进化学习库，查找历史成功模式、踩坑记录或进化规约。

    Args:
        query: 搜索关键词（中文或英文）
        category: 检索范围，可选值: "all"(全部), "success"(成功模式), "bad_cases"(踩坑记录), "evolution"(进化规约)
        target_dir: 项目目录。可省略并使用 RED_CHAMBER_PROJECT_DIR 或插件目录。
    
    Returns:
        匹配的学习条目，包含编号、日期、描述。
    """
    try:
        root = project_root(target_dir)
    except (OSError, ValueError) as error:
        return f"❌ {error}"
    if category != "all" and category not in LEARNING_FILES:
        return f"❌ 无效分类: {category}，可选: all, success, bad_cases, evolution"

    query = query.strip()
    if not query:
        return "❌ 请输入检索关键词"

    selected = LEARNING_FILES.values() if category == "all" else [LEARNING_FILES[category]]
    targets = [root / "learnings" / filename for filename, _ in selected]
    if not any(path.is_file() for path in targets):
        return f"📭 经验库暂无记录：{root / 'learnings'}"

    results = []
    query_lower = query.lower()

    for filepath in targets:
        if not filepath.is_file():
            continue
        content = filepath.read_text(encoding="utf-8")
        # 按 ### 标题分割条目
        entries = re.split(r"(?m)(?=^### )", content)
        for entry in entries:
            if not entry.startswith("### "):
                continue
            if query_lower in entry.lower():
                # 提取前 3 行作为摘要
                lines = entry.strip().split("\n")
                header = lines[0].replace("### ", "").strip()
                summary = " | ".join(l.strip("- ") for l in lines[1:4] if l.strip().startswith("-"))
                source = filepath.name.replace(".md", "")
                results.append(f"【{source}】{header}\n  {summary}")

    if not results:
        return f"📭 未找到与「{query}」相关的学习记录"

    return "\n\n".join(results[:10])  # 最多返回 10 条


# ──────────────────────────────────────────────
# 工具 3: 工作流路由
# ──────────────────────────────────────────────

@mcp.tool()
def workflow_route(requirement: str) -> str:
    """根据用户需求推荐工作流和参与角色。

    Args:
        requirement: 用户需求描述（中文或英文）。
    """
    workflow, description, roles = route_workflow(requirement)
    return f"{WORKFLOW_NAMES[workflow]}\n描述: {description}\n涉及角色: {', '.join(roles)}"


# ──────────────────────────────────────────────
# 工具 4: 团队角色信息
# ──────────────────────────────────────────────

ROLE_INFO = {
    "王熙凤": {
        "id": "dream-of-the-red-chamber-team-lead",
        "role": "交付总监",
        "responsibilities": ["全局调度与流程编排", "安全合规审计", "质量把关与交付总结", "自进化复盘执行"],
        "trigger": "所有项目均需",
    },
    "林黛玉": {
        "id": "dream-of-the-red-chamber-product-manager",
        "role": "产品经理",
        "responsibilities": ["PRD 撰写", "需求分析", "数据指标体系设计", "脱敏口径定义"],
        "trigger": "仅需 PRD / 需求分析",
    },
    "惜春": {
        "id": "dream-of-the-red-chamber-ui-designer",
        "role": "UI/UX 设计师",
        "responsibilities": ["视觉设计与交互流程", "BI 大屏设计", "多租户与脱敏展示"],
        "trigger": "仅需 UI / BI 大屏设计",
    },
    "妙玉": {
        "id": "dream-of-the-red-chamber-ai-engineer",
        "role": "AI 工程师",
        "responsibilities": ["Prompt/RAG 设计", "防注入策略", "NL2SQL 设计", "MCP 工具 Schema 设计"],
        "trigger": "仅需 Prompt / RAG / NL2SQL / MCP 设计",
    },
    "香菱": {
        "id": "dream-of-the-red-chamber-ml-engineer",
        "role": "ML 工程师",
        "responsibilities": ["数据清洗与特征工程", "模型训练与微调", "差分隐私建模"],
        "trigger": "仅需 Python 建模 / 微调",
    },
    "贾宝玉": {
        "id": "dream-of-the-red-chamber-architect",
        "role": "架构师",
        "responsibilities": ["系统架构设计", "4A 鉴权与 RLS 设计", "技术选型", "增量任务分解"],
        "trigger": "仅需架构评审",
    },
    "薛宝钗": {
        "id": "dream-of-the-red-chamber-engineer",
        "role": "工程师",
        "responsibilities": ["业务编码实现", "安全编码（参数化 SQL、脱敏）", "审计日志埋点"],
        "trigger": "仅需代码实现",
    },
    "紫鹃": {
        "id": "dream-of-the-red-chamber-qa-engineer",
        "role": "QA 工程师",
        "responsibilities": ["功能测试与安全测试", "权限渗透测试", "防退化回归测试", "数据画像"],
        "trigger": "仅需测试 / 数据洞察报告",
    },
    "探春": {
        "id": "dream-of-the-red-chamber-devops",
        "role": "DevOps 工程师",
        "responsibilities": ["CI/CD 配置", "容器化部署", "云原生配置", "环境变量管理"],
        "trigger": "仅需部署 / CI/CD",
    },
}

SINGLE_AGENT_ROUTES = {
    "prd": "林黛玉", "需求": "林黛玉", "需求分析": "林黛玉",
    "ui": "惜春", "设计": "惜春", "大屏": "惜春", "界面": "惜春",
    "prompt": "妙玉", "rag": "妙玉", "nl2sql": "妙玉", "注入": "妙玉", "mcp": "妙玉",
    "建模": "香菱", "微调": "香菱", "特征": "香菱", "训练": "香菱", "数据清洗": "香菱",
    "架构": "贾宝玉", "architecture": "贾宝玉", "鉴权": "贾宝玉", "rls": "贾宝玉",
    "代码": "薛宝钗", "编码": "薛宝钗", "实现": "薛宝钗",
    "测试": "紫鹃", "qa": "紫鹃", "数据画像": "紫鹃",
    "部署": "探春", "ci/cd": "探春", "devops": "探春", "容器": "探春",
}


@mcp.tool()
def team_role_info(role_name: Optional[str] = None) -> str:
    """获取红楼智数专家团成员的角色信息。

    Args:
        role_name: 可选，角色中文名（如"林黛玉"、"贾宝玉"）。不传则列出全部 9 位成员。

    Returns:
        角色详细信息：ID、职责、触发场景。
    """
    if role_name:
        if role_name in ROLE_INFO:
            info = ROLE_INFO[role_name]
            duties = "\n".join(f"  - {r}" for r in info["responsibilities"])
            return f"**{role_name}** — {info['role']}\nAgent ID: `{info['id']}`\n职责:\n{duties}\n触发场景: {info['trigger']}"
        return f"❌ 未找到角色「{role_name}」，可用角色: {', '.join(ROLE_INFO.keys())}"

    lines = ["## 红楼智数专家团 — 9 角色总览\n"]
    lines.append("| 角色 | 姓名 | Agent ID | 触发场景 |")
    lines.append("|------|------|----------|---------|")
    for name, info in ROLE_INFO.items():
        lines.append(f"| {info['role']} | {name} | `{info['id']}` | {info['trigger']} |")

    return "\n".join(lines)



# ──────────────────────────────────────────────
# 工具 5: Spring AI 架构与编码规范速查
# ──────────────────────────────────────────────

SPRING_AI_GUIDE = {
    "架构设计": {
        "框架": "Spring Boot 3.x + Spring AI 1.x",
        "依赖管理": "Maven/Gradle，`spring-ai-bom` 必须在 `<dependencyManagement>` 中声明版本",
        "核心模块": [
            "`spring-ai-starter-model-openai` — 模型调用",
            "`spring-ai-starter-vector-store-pgvector` — pgvector 向量存储",
            "`spring-ai-starter-mcp-client` — MCP Client 集成",
        ],
        "向量存储选型": {
            "pgvector": "已有 PostgreSQL 的关系型场景",
            "Redis Stack": "低延迟缓存场景",
            "Milvus": "大规模向量检索场景",
        },
        "安全层": "Spring Security + OAuth2 Resource Server + JWT，`SecurityFilterChain` 配置 4A 鉴权拦截",
        "审计": "Spring AOP + Micrometer，`@Aspect` 切面采集审计日志",
    },
    "编码规范": {
        "ChatClient": "编写 `ChatClient` 调用层，含 `defaultSystem` 系统提示词与 `Advisor` 链",
        "Advisor链": "`QuestionAnswerAdvisor`（RAG 检索增强）+ `SafeGuardAdvisor`（内容安全过滤）链式调用",
        "VectorStore": "`@Bean VectorStore` 配置（pgvector / Redis Stack）",
        "Tool注册": "`@Tool` 函数注册，自动生成 JSON Schema 供 LLM 调用",
        "MCP集成": "`spring-ai-starter-mcp-client` 集成外部 MCP Server",
        "安全拦截": "Spring Security `SecurityFilterChain` 必须配置 JWT 解析 + 4A 权限拦截，API 路径按 `/api/**` 统一拦截",
    },
    "AI方案设计": {
        "ChatClient提示词": "设计 `ChatClient` 系统提示词与 `Advisor` 链编排方案",
        "Tool方案": "设计 `@Tool` 函数注册方案（含工具描述、参数 Record 定义、返回 Schema）",
        "MCP集成方案": "设计 `spring-ai-starter-mcp-client` 集成方案以调用外部 MCP Server",
    },
}


@mcp.tool()
def spring_ai_guide(topic: str = "all") -> str:
    """获取 Spring AI 企业级架构与编码规范速查。

    Args:
        topic: 查询主题，可选值: "all"(全部), "架构设计", "编码规范", "AI方案设计"

    Returns:
        Spring AI 架构设计、编码规范或 AI 方案设计指南。
    """
    if topic == "all":
        lines = ["## Spring AI 企业级开发规范速查\n"]
        for section, items in SPRING_AI_GUIDE.items():
            lines.append(f"### {section}")
            if isinstance(items, dict):
                for k, v in items.items():
                    if isinstance(v, list):
                        lines.append(f"- **{k}**:")
                        for vi in v:
                            lines.append(f"  - {vi}")
                    elif isinstance(v, dict):
                        lines.append(f"- **{k}**:")
                        for vk, vv in v.items():
                            lines.append(f"  - {vk}: {vv}")
                    else:
                        lines.append(f"- **{k}**: {v}")
            lines.append("")
        return "\n".join(lines)

    if topic in SPRING_AI_GUIDE:
        items = SPRING_AI_GUIDE[topic]
        lines = [f"## Spring AI {topic}\n"]
        if isinstance(items, dict):
            for k, v in items.items():
                if isinstance(v, list):
                    lines.append(f"- **{k}**:")
                    for vi in v:
                        lines.append(f"  - {vi}")
                elif isinstance(v, dict):
                    lines.append(f"- **{k}**:")
                    for vk, vv in v.items():
                        lines.append(f"  - {vk}: {vv}")
                else:
                    lines.append(f"- **{k}**: {v}")
        return "\n".join(lines)

    return f"❌ 无效主题: {topic}，可选: all, 架构设计, 编码规范, AI方案设计"



# ──────────────────────────────────────────────
# 入口
# ──────────────────────────────────────────────

if __name__ == "__main__":
    mcp.run()
