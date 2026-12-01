---
name: zhilian-desktop-dev
description: >-
  当任务是在 D:\Bot\zhilian（Electron 桌面端 + React 前端 + 可移植 Node 服务端）上改代码、跑测试、
  排查 typecheck/测试失败、加语言包、动工作区备份（.lianbanbackup）或打包发布时使用。
  涵盖：开发命令与端口、三层测试结构与铁律（不许 sleep、fake CLI 走 spawnCli、HOME 指向临时目录）、
  文件体积棘轮与 catalog 金样测试、i18n 工作流（en.json 为源、source-hashes 校验）、
  备份魔数与加密格式、dist-server 是构建产物不许手改。
---

# zhilian 桌面端开发（Electron + React + Node 服务端）

## 开发命令（Node 24+ / pnpm）

```sh
pnpm dev:server    # 服务端 → 127.0.0.1:8799
pnpm dev           # 前端 → http://127.0.0.1:5199
pnpm dev:desktop   # Electron 壳（需保持 server + vite 运行）
pnpm typecheck     # tsc -b + tsconfig.server.json 两段
pnpm test          # vitest 全套（串行跑，文件间不并行）
pnpm check:electron
```

- 数据目录在 `~/.lianban/`（bots、transcripts、config.json 含密钥）。测试框架会把 HOME 指到临时目录，别破坏这一点。
- `dist-server/` 是构建产物，永不手改、不进 PR；发布时由 `pnpm build:server` 重新生成。

## 测试三层结构与铁律

- **单元**：registry/bus/store，用 `server/testing/fake-driver.ts`。
- **驱动契约**：`claude.test.ts`/`codex.test.ts` 拉起 `server/testing/fake-*.ts` 假 CLI，用 `recordEvents(...).until(...)` 等事件，**禁止 sleep 等超时**。假 CLI 必须经 `spawnCli`/`execCli` 启动（Windows 下解析到 Node）。
- **API 冒烟**：`index.test.ts` 起真服务、临时 HOME、打 HTTP 面。
- 两个体积棘轮：`scripts/testing/file-size-ratchet.test.ts`（>1000 行源文件清单只许减）与 index 路由棘轮；改 agents catalog 要 `UPDATE_AGENTS_CATALOG_GOLDENS=1` 重录金样并手移 `BUDGET_BASELINE`。
- `scripts/testing/vitest-shard-weights.json` 只许列真实存在的测试文件，删测试要同步删权重条目（duration-sequencer 测试会守卫）。

## i18n 工作流

- `src/locales/en.json` 是唯一源；新语言 = 复制 en.json → `src/locales/<code>.json` → 在 `src/locales/index.ts` 注册 → `pnpm i18n:check`。
- `source-hashes.json` 记录每个 locale 已接受的**英文源值 sha256**；改了 en.json 的值就必须刷新对应 hash，否则 check 报 "English source changed"。
- `vocabulary.test.ts` 守卫品牌词与术语一致，改文案先看它的规则表。

## 工作区备份（server/workspace-backup.ts + electron/company-backups.mjs）

- 加密归档 `.lianbanbackup`：魔数 `LBN-WORKSPACE-1\n`（16 字节），header = 魔数 + 16B salt + 12B iv，AES-256-GCM，tag 在文件尾 16 字节，AAD 绑定 header。
- 上限 10 GB / 10 万条目；manifest 校验路径遍历、大小写碰撞、符号链接、父目录合法性。
- **旧的 `OMB-WORKSPACE-1` 魔数与 `.ombbackup` 兼容层已按决定移除**：不要把旧魔数加回来；旧版导出的备份不再可导入。

## 常见坑

- Windows 上 `sys.stdin.isatty()` 对 NUL 返回 True，判定终端要再加 `GetConsoleMode`。
- `asyncio.wait_for` 取消不了同步阻塞调用；超时任务放独立 daemon 线程 + `join(timeout)`。
- CLI 入口 `__main__.py` 要 `raise SystemExit(main())`，否则 `python -m pkg` 恒返回 0。
