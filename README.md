# 红楼智数专家团 · RedChamber-Swarm

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Type: Multi-Agent](https://img.shields.io/badge/Type-Multi--Agent-blue.svg)](#)
[![Version](https://img.shields.io/badge/Version-1.9.6-brightgreen.svg)](https://github.com/giifft/Dream-of-the-Red-Chamber/releases)
[![Platform](https://img.shields.io/badge/Platform-WorkBuddy%20%7C%20Codex%20%7C%20CodeBuddy-orange.svg)](#)
[![MCP Server](https://img.shields.io/badge/MCP-Server-green.svg)](#mcp-server)
[![Spring AI](https://img.shields.io/badge/Spring%20AI-Supported-brightgreen.svg)](#mcp-server)
[![验证](https://github.com/giifft/Dream-of-the-Red-Chamber/actions/workflows/verify.yml/badge.svg)](https://github.com/giifft/Dream-of-the-Red-Chamber/actions/workflows/verify.yml)

> 9 位红楼角色扮演的全栈 AI 开发团队 —— 从 PRD 到 DevOps 全链路 SOP 协作，内建自进化记忆库与 MCP 工具链。

---

## 一句话

把一次性的 AI 编码助手，变成一支**有记忆、会复盘、按 SOP 协作**的 9 人专家团。

---

## 运行机制

```mermaid
flowchart LR
    subgraph 输入
        Q[用户需求]
        L[历史经验库]
    end

    subgraph 九人协作链
        TL[王熙凤·调度] --> PM[林黛玉·PRD]
        PM --> UI[惜春·设计]
        UI --> AI[妙玉·AI]
        AI --> ML[香菱·建模]
        ML --> AR[贾宝玉·架构]
        AR --> EG[薛宝钗·编码]
        EG --> QA[紫鹃·测试]
        QA --> DO[探春·部署]
    end

    subgraph 闭环
        DO --> 交付
        交付 --> |成功| SP[沉淀经验]
        交付 --> |踩坑| BC[记录缺陷]
        SP & BC --> L
    end

    Q & L --> TL
```

---

## 核心特性

| 特性 | 说明 |
|------|------|
| **9 角色 SOP 协作** | 王熙凤调度，林黛玉写 PRD，贾宝玉做架构，薛宝钗编码，紫鹃测试，探春部署 —— 各司其职，按序流转 |
| **自进化记忆库** | `learnings/` 目录持久化成功模式 (SP)、踩坑记录 (BC)、进化规约 (EP)，按当前项目保存和检索经验，支持跨会话复用 |
| **MCP Server** | 通过 MCP stdio 提供 5 个本地工具 |
| **5 种敏捷战队** | AI-RAG · 算法建模 · 安全加固 · AI-Agent · MCP Server —— 按需裁剪 SOP，仅激活最小子团队 |
| **Spring AI 指南** | 角色提示词和 MCP 速查覆盖 Spring AI 1.x 的架构、主要依赖和编码规范 |
| **企业安全规范** | 角色提示词提供 4A 鉴权、RLS 行级隔离、敏感数据脱敏及 Prompt 注入防护的设计与审查指引 |
| **2026 技术理念** | A2A 协议 · Human-on-the-Loop · Agentic RAG · GraphRAG · Computer Use · AgentOps · MCP 2026 无状态协议 |
| **防退化测试** | QA 每次变更以历史 Bad Cases 为阻击集回归验证，防止旧 Bug 复发 |
| **多平台入口** | Codex 本地插件、WorkBuddy / CodeBuddy 团队清单、支持 stdio 的 MCP 客户端和网页端引导词 |

---

## 快速开始

先从 [Releases](https://github.com/giifft/Dream-of-the-Red-Chamber/releases) 下载并解压源码，或检出固定版本：

```bash
git clone --branch v1.9.6 https://github.com/giifft/Dream-of-the-Red-Chamber.git
cd Dream-of-the-Red-Chamber
```

### Codex

先安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，并确认启动 Codex 的环境可以找到 `uv`。MCP 服务需要 Python 3.11 或更高版本，uv 会按需准备解释器和脚本声明的依赖。首次运行需要访问 Python 和软件包下载源。

从检出的仓库根目录执行：

```bash
codex plugin marketplace add .
codex plugin add dream-of-the-red-chamber@redchamber-swarm
```

新开 Codex 会话，使用插件中的 `red-chamber-codex` Skill。可用「请通过 `redchamber-swarm` 的 `team_role_info` 查询紫鹃」验证连接。桌面应用内如未看到新插件，重启应用后再检查。

从 v1.9.5 升级时，在已登记为市场来源的本地目录检出新版本，再运行上面的 `codex plugin add` 命令。v1.9.6 的 Codex 注册名为 `redchamber-swarm`。若仍保留旧版或手动配置的 `red-chamber`，可以在新会话中按注册名选用新版。

### WorkBuddy / CodeBuddy

**WorkBuddy** 提供专家团召唤和自建能力。仓库附带团队清单、角色、头像和 Skill，供按 [WorkBuddy 专家团规范](https://open.workbuddy.cn/docs/expert-team) 集成。WorkBuddy 5.11 的普通对话可读取团队素材，协作需要在支持团队工具的会话中启动。

**CodeBuddy IDE** 的团队导入需要 5.0 或更高版本。在设置中打开「团队 → 导入团队」，选择完整的解压目录，保留 `.codebuddy-plugin/plugin.json` 以及它引用的角色、头像和 Skill。安装后在会话中启用该团队。参见 [CodeBuddy 团队模式说明](https://www.codebuddy.cn/docs/ide/Features/Team)。

团队协作需要客户端已登录、当前账号可调用模型，并能使用 `TeamCreate`、`Agent` 和 `SendMessage`。以实际建队和成员回传结果确认运行状态。

### Claude Desktop / Cursor

在客户端的 MCP JSON 配置中合并以下内容，将脚本路径换成解压目录下的绝对路径。若图形界面找不到 `uv`，将 `command` 换成 uv 的绝对路径。保存后重新加载 MCP 并确认出现 5 个工具。

```json
{
  "mcpServers": {
    "red-chamber": {
      "command": "uv",
      "args": ["run", "--no-project", "--script", "/absolute/path/Dream-of-the-Red-Chamber/mcp_server/server.py"]
    }
  }
}
```

### 网页端 AI

复制 [`prompts/universal_bootstrap.md`](prompts/universal_bootstrap.md) 全文发送给 ChatGPT / Claude / DeepSeek / Kimi 等，AI 会自动模拟王熙凤的心智调度团队。

---

## MCP Server

| 工具 | 功能 |
|------|------|
| `sop_phase_check` | 显示 SOP 产物和验收记录，建议下一必需阶段 |
| `learnings_search` | 按关键词检索学习库（成功模式 / 踩坑 / 进化规约） |
| `workflow_route` | 根据需求自动判断工作流类型（快速 / BugFix / SOP / Spring AI 等） |
| `team_role_info` | 查询 9 位角色的职责与适用场景 |
| `spring_ai_guide` | Spring AI 架构 / 编码 / 方案设计规范速查 |

---

## 自动化脚本

```bash
# 在当前项目创建缺失的三份空白经验库文件，可重复运行
python3 scripts/check_sop_phase.py --target-dir "/path/to/project" --init-learnings

# 查看阶段状态或下一个必需阶段
python3 scripts/check_sop_phase.py --target-dir "/path/to/project" --list
python3 scripts/check_sop_phase.py --target-dir "/path/to/project" --next

# 从本仓库的 Git 记录提取经验（预览）
python3 scripts/learnings_summary.py --dry-run

# 验证发布清单、CLI 路由和 MCP stdio 调用
python3 tests/test_package.py
python3 skills/dream-team-workflow/scripts/run_evals.py
uv run --no-project --script tests/test_mcp.py
```

使用 MCP 检查或检索其他项目时，对 `sop_phase_check` 和 `learnings_search` 传同一个项目绝对路径 `target_dir`，或在 MCP 配置的 `env` 中设置 `RED_CHAMBER_PROJECT_DIR`。两者均省略时使用插件目录。复盘文件保存在目标项目的 `learnings/`。

SOP 会识别 PRD、架构文档和代码。QA 与交付验收依据当前项目根目录的 `.red-chamber-sop.json`。验收方将实际结论和项目内报告路径写入该文件。每次任务更新记录，避免沿用上一轮的结论。示例如下：

```json
{
  "phase7": {"status": "pass", "evidence": "docs/qa-report.md"},
  "phase9": {"status": "pass", "evidence": "docs/delivery-report.md"}
}
```

通过记录必须指向非空报告。QA 未通过时写入 `status: fail`，在报告里说明阻塞项。此时部署和交付验收的前置检查均不通过。各客户端验证状态以对应 Release 为准。

---

## 项目结构

```
├── agents/                 9 个角色定义（扁平 frontmatter）
├── avatars/                角色头像
├── learnings/              自进化记忆库 (SP/BC/EP + 版本快照)
├── mcp_server/             MCP Server 实现（5 个工具）
├── scripts/                自动化脚本
├── skills/                 团队协作 Skill
│   ├── dream-team-workflow/   多 Agent 调度版（含共享路由与评测用例）
│   └── red-chamber-codex/     Codex 单 Agent 版
├── plugin/                 plugin.json（权威源）
├── .codebuddy-plugin/      CodeBuddy 适配（与权威源 MD5 一致）
├── .workbuddy-plugin/      WorkBuddy 适配（与权威源 MD5 一致）
├── .mcp.json               MCP 注册配置
├── _shared/                公共规则核心（team-core.md）
├── AGENTS.md               协作铁律（四条正则 + 五条红线 + 路由表）
├── CLAUDE.md               Claude 系指引
└── README.md
```

---

## 技术栈

| 领域 | 支持 |
|------|------|
| 后端 | Python (FastAPI) · Java (Spring Boot 3.x + Spring AI 1.x) · Go · Node.js |
| 前端 | React · Vue · Svelte · Next.js |
| AI/ML | LangChain · LangGraph · AutoGen · FastMCP · PyTorch |
| 向量存储 | pgvector · Redis Stack · Milvus · Chroma |
| 安全 | Spring Security · OAuth2 · JWT · 4A · RLS |
| 部署 | Docker · Kubernetes · CI/CD |

---

## Changelog

| 版本 | 日期 | 要点 |
|------|------|------|
| v1.9.6 | [Release](https://github.com/giifft/Dream-of-the-Red-Chamber/releases/tag/v1.9.6) | Codex 采用独立 MCP 注册名，支持与旧版入口并存。CI 验证源码包内的插件清单与资源 |
| v1.9.5 | 2026-11-30 | 修复 MCP 安装与跨目录启动，统一 CLI/MCP 路由和 SOP 检查，按项目检索经验，更新 Spring AI 依赖与 MIT 许可证入口 |
| v1.9.4 | 2026-07-31 | 第八轮审计：server.py WORKFLOW_RULES 改用 regex 匹配（修复通配符语义丢失 + human-in-the-loop 空格变体漏匹配）；route_workflow.py 死代码大写关键词修正（4A/SSO/RBAC/ABAC/HITL → 小写）；team-core.md 补 4 章节（274→325 行）；red-chamber-codex/SKILL.md 补 3 章节（284→323 行）；章节覆盖率 100% |
| v1.9.3 | 2026-07-30 | 第六轮审计：server.py 关键词与 route_workflow.py 10 组精确对齐；三份 plugin.json 统一；red-chamber-codex/SKILL.md 补 8 章节（153→284 行）；team-core.md 补 5 敏捷战队+管理章节（194→274 行） |
| v1.9.2 | 2026-07-30 | 第五轮审计：路由优先级守卫（has_large_scale）；角色构建改追加式 append；SKILL.md 全量同步补 13 章节；agentops 关键词去重；3 个敏捷战队独立章节 |
| v1.9.1 | 2026-07-31 | 第四轮审计：MCP Server 关键词从 40→192 个；skill 内 learnings 与项目级同步；team-core/codex 路由表补齐；evals 12→16 条 |
| v1.9.0 | 2026-07-28 | 2026 技术理念 + MCP 2026-07-28 协议规范增量注入（20 项映射，35 条能力项） |
| v1.8.1 | 2026-07-28 | SKILL.md frontmatter 补 agents 字段修复 TeamCreate |
| v1.8.0 | 2026-07-26 | A2A 协议 + 结构化交接 + HOTOL + 语义缓存 + 混沌测试 |
| v1.4.x | 2026-06 | 初始 9 角色 SOP + 自进化记忆库 + MCP Server |
