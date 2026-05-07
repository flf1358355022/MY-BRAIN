# 使用手册

## 一、启动

```bash
# 首次（会拉镜像 + build api 容器）
bash scripts/dev-up.sh

# 停止
bash scripts/dev-down.sh

# 重启某个服务
docker compose restart api
```

## 二、写笔记的 3 种方式

### 方式 1：直接写文件（最自由）

直接在 `notes/` 下创建任意 .md 文件即可，建议带 frontmatter：

```markdown
---
title: 我的第一篇
date: 2026-05-07
project: my-project
type: project
tags: [test]
summary: 一句话摘要
---

正文...
```

刷新首页 → 立即可见。索引会在下次 `/api/reindex` 或新归档时更新。

### 方式 2：通过 API 归档（推荐给 AI 用）

```bash
curl -X POST http://localhost:8765/api/archive \
  -H "Content-Type: application/json" \
  -d '{
    "title": "讨论标题",
    "project": "danube-topcars",
    "tags": ["AI", "估值"],
    "summary": "一句话摘要",
    "actions_taken": ["做了什么 1", "做了什么 2"],
    "key_insights": ["关键洞察 1"],
    "next_steps": ["待办 1"]
  }'
```

→ 自动生成 `notes/90-ai-conversations/2026-XX-XX-讨论标题.md`，自动索引。

### 方式 3：用 Obsidian（最舒服）

把 `notes/` 设为 Obsidian Vault：
- 享受双链 `[[...]]`、图谱视图、各种插件
- 同时 MY-BRAIN 网页能看到、能搜到

## 三、API 接口速查

| Method | Path | 用途 |
|---|---|---|
| GET | `/api/health` | 健康检查 |
| GET | `/api/stats` | 首页统计（总数/项目/标签云） |
| GET | `/api/notes?limit=50&type=ai-chat&project=xxx` | 列表 |
| GET | `/api/notes/{path}` | 读单篇全文 |
| POST | `/api/archive` | AI 对话归档 |
| GET | `/api/search?q=关键词&limit=20` | 全文搜索 |
| POST | `/api/reindex` | 重建全部索引 |

## 四、常用运维命令

```bash
# 查看日志
docker compose logs -f api
docker compose logs -f meilisearch

# 进容器调试
docker compose exec api bash

# 重建索引（修改了大量笔记后）
bash scripts/reindex.sh

# 备份
tar -czf brain-backup-$(date +%F).tar.gz notes/ .docker-data/

# 完全重置（**会删数据**）
docker compose down -v
rm -rf .docker-data
```

## 五、Git 同步

```bash
# 日常提交
cd ~/IdeaProjects/MY-BRAIN
git add notes/  # 只提笔记
git commit -m "notes: $(date +%F) 新增 N 篇"
git push

# 也可以加自动 commit cron
echo "0 22 * * * cd ~/IdeaProjects/MY-BRAIN && git add . && git commit -m 'auto-archive' && git push" | crontab -
```

## 六、给 AI 用的 prompt

见 [COPILOT-INTEGRATION.md](COPILOT-INTEGRATION.md)。

## 七、常见问题

**Q：8088 端口被占？**  
改 `.env` 里的 `WEB_PORT=18088`，重启即可。

**Q：怎么从 Win 端访问？**  
浏览器开 `http://10.211.55.2:8088`（Mac IP）。

**Q：笔记没出现在首页？**  
1. 必须以 `.md` 结尾
2. 必须不在 `_templates/` 或下划线开头目录
3. 试 `bash scripts/reindex.sh`

**Q：搜索不到？**  
`POST /api/reindex` 重建索引。
