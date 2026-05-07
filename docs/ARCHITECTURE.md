# 架构设计

## 设计原则

1. **本地优先**：数据全部存在宿主目录的 markdown 文件，不依赖任何云
2. **可移植**：只需 Docker，跨 Mac/Linux 一键迁移（拷 `notes/` + `.docker-data/` 即可）
3. **AI 原生**：所有接口对 Agent 友好（JSON、CORS、明确语义）
4. **加层不动主干**：未来加向量检索/Obsidian 集成都是叠加，不动 markdown 文件

## 三容器栈

### 1. `meilisearch`（搜索引擎）
- 镜像：`getmeili/meilisearch:v1.10`
- 端口：`7700`（暴露）
- 卷：`./.docker-data/meilisearch:/meili_data`
- 健康检查：`GET /health` 返回 `available`
- 内存：256MB（够用，索引几千篇笔记轻松）

### 2. `api`（FastAPI 笔记服务）
- 自构建：`./api/Dockerfile` (python:3.12-slim)
- 端口：容器 `8000` → 宿主 `8765`
- 卷：`./notes:/notes`（**关键**：宿主 markdown 直接挂进容器）
- 依赖：等 meilisearch healthy
- 内存：256MB

### 3. `web`（nginx 静态 + 反代）
- 镜像：`nginx:1.27-alpine`
- 端口：容器 `80` → 宿主 `8088`
- 卷：`./nginx/html`（首页）+ `./nginx/nginx.conf`
- 反代规则：`/api/*` → `api:8000`
- 内存：64MB

总内存上限：~576MB

## 数据流

### 写入（AI 归档）
```
Copilot/Claude
    ↓ POST /api/archive  (JSON: title/project/tags/summary/...)
nginx :8088
    ↓ 反代
fastapi :8000
    ├── 写文件 → notes/90-ai-conversations/YYYY-MM-DD-{slug}.md (frontmatter + 正文)
    └── 增量索引 → meilisearch (单文档 add_documents)
```

### 读取（首页/搜索）
```
浏览器 → nginx → fastapi
                  ├── /api/stats    扫描 notes/ 聚合
                  ├── /api/notes    文件系统列表
                  ├── /api/search   → meilisearch 检索
                  └── /api/notes/{path}  读单篇
```

## 端口规划

| 服务 | 容器 | 宿主 | 备注 |
|---|---|---|---|
| nginx | 80 | 8088 | 用户访问入口 |
| api | 8000 | 8765 | 给 Agent 用 |
| meilisearch | 7700 | 7700 | 调试用，可关 |

避开 agent-blog 占用的 80/443/5432/6379/9200。

## 索引设计（Meilisearch）

字段：
```js
{
  id: md5(rel_path),         // 主键（稳定）
  path: "90-ai-conversations/2026-05-07-xxx.md",
  title: "...",
  content: "..." (前 5000 字),
  summary: "...",
  tags: [...],
  project: "...",
  type: "ai-chat",
  date: "2026-05-07",
  mtime: 1715065200
}
```

可搜索字段：`title, content, summary, tags, project`
可过滤字段：`type, project, tags`
可排序字段：`mtime, date`

## 安全考虑

- 默认监听 `0.0.0.0`，**仅适合内网/本地使用**
- 暴露公网必须：① 加 nginx basic auth ② Meili master key 改强 ③ HTTPS
- API 路径遍历已防护：`/api/notes/{path}` resolve 后必须在 `NOTES_DIR` 子目录

## 扩展点（v2 想法）

- [ ] 嵌入式语义搜索（Meilisearch v1.10+ 支持 vector store）
- [ ] Obsidian 集成（同 vault 即可）
- [ ] WebSocket 实时统计推送
- [ ] OpenAPI 自动暴露给 LLM Tool Use
- [ ] 多用户（加 JWT）
