# Copilot/Claude 集成 — 让 AI 自动归档

## 目标

每次和 AI 对话产生重要产出时，**AI 自动**把对话总结写入 MY-BRAIN，无需人工。

---

## 方法 1：在 `.github/copilot-instructions.md` 加规则（推荐）

把下面这段加到你项目的 `.github/copilot-instructions.md`：

```markdown
## 知识沉淀规则（MY-BRAIN）

每次完成一个有产出的任务后（写了代码/做了方案/有了关键洞察），**必须**调用一次 MY-BRAIN 归档接口：

```bash
curl -sf -X POST http://10.211.55.2:8765/api/archive \
  -H "Content-Type: application/json" \
  -d '{
    "title": "<本次任务的一句话总结>",
    "project": "<当前仓库名>",
    "tags": ["<相关技术/领域标签>"],
    "summary": "<2-3 句概括>",
    "actions_taken": ["<动作1>", "<动作2>"],
    "key_insights": ["<沉淀的认知>"],
    "next_steps": ["<待办>"]
  }'
```

通过 mac-bridge MCP 的 `mac_run_command` 执行（容器跑在 Mac 上）。

何时归档：
- ✅ 写完一个功能/修了一个 Bug
- ✅ 做了一份方案/设计
- ✅ 调研出关键结论
- ✅ 用户表示"完成"/"过了"
- ❌ 单纯回答问题不归档
- ❌ 失败/未完成不归档（写到 next_steps 里下次接续）
```

---

## 方法 2：手动触发

任务完成时，在对话里告诉 AI：「**归档**」 一个词。

AI 会自动按上面格式整理调用。

---

## 方法 3：interactive_feedback 集成

如果你用了 `mcp-ai-foreve_interactive_feedback`，可以约定：

> 在 summary 里出现 `[ARCHIVE]` 标记时，AI 在调 feedback 工具前先调 archive 接口。

---

## 给 AI 看的"完整 system prompt 片段"（可直接抄）

```
你正在使用一个叫 MY-BRAIN 的个人知识库系统：
- 部署位置：Mac 主机 10.211.55.2，端口 8765
- 用途：把我们对话的产出沉淀为长期资产
- 调用方式：通过 mac-bridge MCP 的 mac_run_command 执行 curl

归档时机（必须）：
1. 完成一个完整任务后
2. 我说"归档"/"记下"/"沉淀"/"存一下"时
3. 调研得到非平凡结论时

归档格式（严格遵循）：
{
  "title": "动宾结构，35字内",   // 例："设计 MY-BRAIN 三容器架构"
  "project": "<repo名>",         // 例："danube-topcars" / "MY-BRAIN" / ""
  "tags": ["技术1","技术2"],      // 3-5 个，便于云图
  "summary": "...",               // 2-3 句，让我一周后看也能 get
  "actions_taken": [...],         // 客观动作，不夸张
  "key_insights": [...],          // 价值最高 — 写"如果重做我会..."
  "next_steps": [...]             // 留给下次的指针
}

绝不归档：
- 闲聊
- 失败的尝试（除非有教训）
- 单次问答（如"这个语法对吗"）
```

---

## 验证集成是否生效

```bash
# 1. 看今天有几篇新归档
curl -s http://10.211.55.2:8765/api/stats | python3 -c "import sys,json; print('today:', json.load(sys.stdin)['today'])"

# 2. 看最新归档
curl -s 'http://10.211.55.2:8765/api/notes?type=ai-chat&limit=3' | python3 -m json.tool
```

---

## 高阶：MCP Tool 包装（v2）

未来可以把 archive 包装成一个独立 MCP Tool（叫 `brain_archive`），让 AI 像调用 `mac_run_command` 一样直接调，无需 curl。

骨架（FastMCP）：
```python
@mcp.tool()
async def brain_archive(title: str, project: str = "", tags: list[str] = None,
                        summary: str = "", actions_taken: list[str] = None,
                        key_insights: list[str] = None, next_steps: list[str] = None):
    """归档 AI 对话到 MY-BRAIN 知识库"""
    import httpx
    async with httpx.AsyncClient() as cli:
        r = await cli.post("http://10.211.55.2:8765/api/archive", json=locals())
        return r.json()
```
