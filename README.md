# MY-BRAIN — 个人 AI 知识/记忆库

> **本地优先 · AI 原生 · Markdown 永远是你的**
>
> 由 Copilot/Claude 自动归档对话 → 你只做 "挑/删/标" → 跨工作区/跨会话的知识复利。

## 核心特性

| 能力 | 实现 |
|---|---|
| 📝 **本地存储** | 纯 Markdown + Git，永远不锁定 |
| 🤖 **AI 自动归档** | Copilot/Claude 完成任务时调 `POST /api/archive` 一键沉淀 |
| 🔍 **毫秒级搜索** | Meilisearch 全文检索（中文友好） |
| 🎨 **Neon Cyber 首页** | 实时统计 + 搜索 + 最近对话 + 标签云 |
| 🔌 **MCP 友好** | 任何支持 MCP 的 Agent 都能读写 |
| 🐳 **一键部署** | Docker Compose，三容器（nginx + fastapi + meilisearch） |
| 📁 **PARA 结构** | inbox / projects / areas / resources / archive |

## 架构

```
┌─────────────────────────────────────────────────────┐
│  浏览器 → http://<host>:8088  (Neon Cyber 首页)      │
│  Agent  → http://<host>:8765/api/archive            │
└─────────────────────────────────────────────────────┘
                       │
       ┌───────────────┴────────────────┐
       │      Docker Compose 栈          │
       │                                 │
       │  ┌─────────┐  ┌─────────┐  ┌───────────┐ │
       │  │ nginx   │  │ fastapi │  │meilisearch│ │
       │  │ :8088   │  │  :8765  │  │   :7700   │ │
       │  └─────────┘  └────┬────┘  └─────┬─────┘ │
       │                    │             │       │
       └────────────────────┼─────────────┼───────┘
                            ▼             ▼
                    ./notes/       ./.docker-data/meilisearch
                    (Markdown)     (索引持久化)
```

## 快速开始

### 1. 准备环境

```bash
cp .env.example .env
# 编辑 .env，至少改 MEILI_MASTER_KEY
```

### 2. 启动栈

```bash
bash scripts/dev-up.sh
# 等待约 15 秒（首次拉镜像 + 启动）
```

### 3. 访问

- 首页：http://localhost:8088
- API：http://localhost:8765/api/health
- Meilisearch：http://localhost:7700（用 master key 访问）

### 4. 写第一篇笔记

```bash
curl -X POST http://localhost:8765/api/archive \
  -H "Content-Type: application/json" \
  -d '{
    "title": "测试归档",
    "project": "MY-BRAIN",
    "tags": ["test"],
    "summary": "Hello world"
  }'
# → notes/90-ai-conversations/2026-XX-XX-测试归档.md
```

## 目录约定（PARA + Johnny.Decimal）

```
notes/
├── 00-inbox/             ← 临时收集，每周清理
├── 10-daily/             ← 日记/工作日志（AI 自动写）
├── 20-projects/          ← 项目级笔记（每个项目一个子目录）
├── 30-areas/             ← 长期关注领域（AI、工程、行业）
├── 40-resources/         ← 收藏/参考（论文、文章、视频）
├── 50-archive/           ← 已归档
├── 90-ai-conversations/  ← AI 对话沉淀（自动生成）
└── _templates/           ← 模板（不参与索引）
```

## 文档

- [架构设计](docs/ARCHITECTURE.md)
- [使用手册](docs/USAGE.md)
- [Copilot/Claude 集成 prompt](docs/COPILOT-INTEGRATION.md)

## License

MIT — 你的知识，你做主。
