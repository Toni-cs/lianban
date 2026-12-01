---
name: lianban-brand-and-format-guard
description: 联伴品牌与数据格式守卫：防止旧上游标识回流、防止旧备份魔数/扩展名被重新引入、i18n 术语一致性维护。当涉及品牌文案、协议标识、备份格式、i18n 术语改动时使用。
---

# 品牌与数据格式守卫

## 品牌边界（实测确立）

- 对外只允许出现 **联伴 / Lianban**。旧上游品牌字符串**全仓零残留**（tracked 文件 `git grep` 与 git 全对象扫描均已验证），任何改动后必须复查保持零命中。
- 禁止把旧品牌字面量写进**任何**新文件——包括本目录（`.codeartsdoer/` 虽被 gitignore，也一律不写）。守卫时以既有守卫测试为准，不复制旧词表。
- **grep 边界**：品牌词 vs 协议标识要分清。协议标识是产品自己的、必须保留：`lianban://pair`（三端：harmony `Models.ets`、`zhilian/.../pair.py`、`zhilian/shared/pairing-link.ts`）、mDNS `_lianban._tcp`、HTTP 头 `x-lianban-companion: 1`、配对 token 前缀 `lianban_pair_`。grep 排查旧标识时不要误伤这些。
- 已知暴露面（用户已接受，不要反复报）：旧 commit SHA 的 GitHub 直链对象仍可访问（彻底清除需新建仓库）；已发布 HAP 安装包内字节含旧标识（产物原样不动）；本地历史备份目录 `D:/Bot_history_backup_20261130-151727` 含完整旧历史（待用户决定删除，**未确认前禁止删除**）。

## 守卫测试（改动相关代码后必跑）

- `zhilian/src/locales/vocabulary.test.ts` — i18n 术语一致性守卫。
- `zhilian/scripts/testing/verification-docs.test.ts` — 文档引用校验。
- 基线提醒：`i18n:check` 存在约 1535 条历史遗留失败，与品牌迁移无关；新改动只要求**不新增**失败。

## 备份格式（单向迁移，禁止回退）

加密工作区备份已**移除双读兼容**，只认：

- 文件魔数：`LBN-WORKSPACE-1\n`（16 字节，`zhilian/server/workspace-backup.ts` 与 `zhilian/electron/company-backups.mjs` 各有一处校验）
- format 字段：`lianban.workspace-backup`
- 扩展名：`.lianbanbackup`（UI accept、HTTP 正则、e2e fixture 同步）
- header 结构：magic 16B + nonce 16B + salt 12B，AES-256-GCM

**禁止**重新引入 legacy 魔数、旧 format 值或 `.ombbackup` 扩展名——旧备份不可恢复是用户明示接受的取舍，回退兼容只会重新暴露旧品牌。改动备份代码时同步检查上述 6 处（server、electron、HTTP、UI 组件、两个测试文件）。

## i18n 术语改动流程

`en.json` 是源语言；改英文源值必须同步刷新 `src/locales/source-hashes.json` 中各 locale 对应 key 的 sha256（记录的是"已接受的英文源值"哈希），否则 vocabulary.test.ts 会报漂移。其他 9 个 locale 文件保持 CRLF，用行级编辑 + JSON 解析校验后再写回。
