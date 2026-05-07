#!/usr/bin/env bash
# 测试归档 API：写一篇示例 AI 对话笔记
set -e

PORT="${API_PORT:-8765}"

curl -sf -X POST "http://localhost:$PORT/api/archive" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "归档接口冒烟测试",
    "project": "MY-BRAIN",
    "tags": ["test", "smoke"],
    "summary": "验证 /api/archive 接口可用性，应在 90-ai-conversations 下产出 markdown 文件。",
    "actions_taken": [
      "调用 POST /api/archive",
      "检查返回 path 字段",
      "检查文件落盘"
    ],
    "key_insights": [
      "归档接口工作正常 = 整个 MY-BRAIN 链路可用"
    ],
    "next_steps": [
      "在 Copilot/Claude 的 prompt 里配置自动归档"
    ]
  }' | python3 -m json.tool
