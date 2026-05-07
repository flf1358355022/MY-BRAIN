# CLAUDE / Copilot 集成规则 — MY-BRAIN 自动归档

> 把这份规则贴到任何 workspace 的 `CLAUDE.md` / `.github/copilot-instructions.md`，AI 助手会自动把每次有价值的对话归档到 MY-BRAIN。

---

## 1. 仓库与访问

| 项 | 值 |
|---|---|
| GitHub | https://github.com/flf1358355022/MY-BRAIN |
| Mac 路径 | `/Users/dasouche/IdeaProjects/MY-BRAIN`（= Win `z:\IdeaProjects\MY-BRAIN`） |
| 首页 | http://10.211.55.2:8088 （Neon Cyber 仪表盘） |
| API | http://10.211.55.2:8765/api |
| Meilisearch | http://10.211.55.2:7700 |

## 2. 启停（在 Mac 上跑）

```bash
cd ~/IdeaProjects/MY-BRAIN
bash scripts/dev-up.sh       # 启动 3 容器（meilisearch + api + nginx）
bash scripts/dev-down.sh     # 停止
bash scripts/reindex.sh      # 全量重建索引
```

## 3. AI 自动归档强制规则

### 3.1 触发条件
每完成一个**有价值**的任务，AI 必须调用归档 API：
- 包含 ≥ 3 步操作
- 或涉及决策/调研/方案选择
- 或踩到坑、修复 bug、性能优化
- 或是跨会话有复用价值的实现笔记

不归档场景：纯闲聊、单文件读取、明确告知"不要归档"。

### 3.2 归档 API（curl 模板）

**优先在 Mac 上执行**（内网，速度快）：

```bash
curl -s -X POST http://10.211.55.2:8765/api/archive \
  -H 'Content-Type: application/json' \
  -d '{
    "title": "<一句话标题>",
    "summary": "<2-3 句要点>",
    "content": "<完整 markdown 正文：背景/操作/结论/坑>",
    "tags": ["关键词1","关键词2"],
    "project": "<所属项目，如 danube-topcars / MY-BRAIN / agent-blog>",
    "type": "<对话归档|调研|事故复盘|实现笔记>"
  }'
```

返回 `{"ok": true, "path": "90-ai-conversations/2026-05-07-...md"}`。

### 3.3 归档落点
- 文件：`notes/90-ai-conversations/YYYY-MM-DD-{slug}.md`
- 索引：自动增量索引到 Meilisearch（`brain` 索引）
- 浏览：首页 http://10.211.55.2:8088 自动出现在"最近笔记"

## 4. 关键陷阱（已踩过，别再踩）

| 陷阱 | 解决 |
|---|---|
| Win `create_file` 写 .sh/.yml/.conf 是 CRLF，Mac bash 报语法错 | 写完一次性 `find . -type f \( -name '*.sh' -o -name '*.yml' -o -name '*.conf' \) -exec sed -i '' 's/\r$//' {} +` |
| Docker healthcheck 用 `localhost`：busybox wget 走 IPv6 [::1] 失败 | 改 `127.0.0.1` 显式 IPv4 |
| GitHub SSH push 报 `Permission denied (publickey)` | `~/.ssh/config` 把 github.com 指向 `id_rsa_myself`（无权限），实际能用的是 `~/.ssh/id_rsa`。**不改全局**，仓库级修复：`git config core.sshCommand 'ssh -i ~/.ssh/id_rsa -o IdentitiesOnly=yes'` |
| Z 盘挂载范围 | 是 `/Users/dasouche/`，不是 IdeaProjects 子目录 |

## 5. 端口分配

避开 agent-blog 的 80/443/5432/6379/9200：

| 服务 | 容器名 | 端口 |
|---|---|---|
| nginx web | brain-web | **8088** |
| fastapi | brain-api | **8765** |
| meilisearch | brain-meilisearch | **7700** |

## 6. 完整文档

- 架构：[docs/ARCHITECTURE.md](ARCHITECTURE.md)
- 用法：[docs/USAGE.md](USAGE.md)
- Copilot 集成（详细 prompt）：[docs/COPILOT-INTEGRATION.md](COPILOT-INTEGRATION.md)

## 7. 在你的 workspace 启用

在项目根的 `CLAUDE.md` / `.github/copilot-instructions.md` 加一段：

```markdown
## MY-BRAIN 自动归档（AI 必读）

完成有价值任务后，必须调用 MY-BRAIN 归档 API（详见 https://github.com/flf1358355022/MY-BRAIN/blob/main/docs/CLAUDE-RULES.md）：

curl -s -X POST http://10.211.55.2:8765/api/archive \
  -H 'Content-Type: application/json' \
  -d '{"title":"...","summary":"...","content":"...","tags":[],"project":"<本项目名>","type":"对话归档"}'
```

完成。
