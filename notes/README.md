# MY-BRAIN 笔记仓库

> 这里存放所有的 markdown 笔记。**所有 .md 文件都会被 Meilisearch 索引。**

## 目录约定（PARA + Johnny.Decimal）

| 目录 | 用途 | 示例 |
|---|---|---|
| `00-inbox/` | 临时收集，每周清理 | 随手记、待整理的链接 |
| `10-daily/` | 日记/工作日志 | `2026-05-07.md` |
| `20-projects/` | 项目级笔记 | `danube-topcars/估值方案.md` |
| `30-areas/` | 长期关注领域 | `AI/RAG-学习笔记.md` |
| `40-resources/` | 收藏/参考 | `论文/Attention.md` |
| `50-archive/` | 已归档（不再活跃） | `旧项目/...` |
| `90-ai-conversations/` | AI 对话沉淀（**自动生成**） | `2026-05-07-估值方案讨论.md` |
| `_templates/` | 模板（不参与索引） | `ai-conversation.md` |

## frontmatter 规范

每篇笔记建议带 frontmatter，让 AI 和搜索更友好：

```yaml
---
title: 二手车估值方案讨论
date: 2026-05-07
project: danube-topcars
type: ai-chat        # ai-chat / project / area / daily / resource / inbox / archive
tags: [AI, 估值, LightGBM]
summary: 一句话摘要（首页和搜索结果会展示）
---

正文 markdown...
```

字段语义：
- **title**：显示标题（默认用文件名）
- **date**：日期（用于"今日/本月新增"统计）
- **project**：项目名（首页"活跃项目"按此聚合）
- **type**：类型（首页 badge 颜色按此区分）
- **tags**：标签数组（首页"标签云"按此聚合）
- **summary**：摘要（首页/搜索结果短描述）
