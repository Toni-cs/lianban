## Engineering Context

```json
{
  "Language Context": [
    "Python",
    "TypeScript",
    "ArkTS"
  ]
}
```

## Project Layout（联伴 / Lianban）

- `harmony/` — HarmonyOS 手机端（ArkTS，DevEco Studio；签名材料在 `harmony/sign/`）
- `zhilian/` — 电脑端 Electron/TypeScript + FastAPI 服务端（pnpm；server 8799 / dev 5199；数据目录 `~/.lianban/`）
- `rule/`、`release/`、`docs/` — 规则、构建产物、文档
- AI 助手知识体系：`skills/*/SKILL.md`（4 个技能）、`agents/*.md`（4 个 agent）、`mcp/mcp_settings.json`（4 个 MCP server）

## Agent 路由

| 任务类型 | 用哪个 agent | 配套技能 |
|---|---|---|
| 实现/修 bug/跑测试 | lianban-dev | zhilian-desktop-dev |
| 品牌排查/格式守卫/i18n 术语 | lianban-guard | lianban-brand-and-format-guard |
| 发版/Release/哈希核对 | lianban-release | lianban-release-pipeline |
| 服务端启停/保活/配对 | lianban-ops | lianban-server-deploy |

## 工作铁律

1. 一律中文回复；证据先行，完成态以 typecheck + 测试 + API 校验为准，不以自述为凭。
2. 本机 Git Bash 残缺（mkdir/ls/head/tail/grep/sed 不可用），文件系统操作写 Python 脚本（`C:\python\python.exe` 或项目 venv）。
3. 动手前先读对应 SKILL.md；涉及品牌文案、备份格式、协议标识必须先读 `skills/lianban-brand-and-format-guard/SKILL.md`。
4. 对外只出现「联伴 / Lianban」；旧上游标识全仓零残留，新文件（含本目录）一律不写旧品牌字面量。
5. 每次任务完成后给出「下一步建议」（优先级排序、可直接执行的选项）。
