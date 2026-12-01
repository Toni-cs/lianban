---
name: lianban-release-pipeline
description: 联伴（Lianban）发布链路操作：构建产物核对、GitHub Release 资产管理、HAP 签名材料、分卷合并。当需要发版、更新 Release 资产、核对安装包哈希、处理 HAP 签名/上架材料时使用。
---

# 联伴发布链路

## 产物位置（本地，勿删勿改字节）

- `D:/Bot/release/联伴-0.1.127-setup.exe` — Windows 安装包
- `D:/Bot/release/联伴-1.0.0.hap` — HarmonyOS 应用包（约 581 KB）
- `D:/Bot/harmony/sign/` — 签名材料：`OpenHarmony.p12`（密钥库）、`lianban-profile.p7b`（Profile）、`profile.json`、证书链（`app-cert-chain.pem`、`rootCA.pem`、`subCA.pem`、`rcert1-3.pem`）、`prepare.py`（签名准备脚本）、`lianban-signed.hap`（已签名产物）

## GitHub Release（v0.1.127）

- 仓库唯一 Release：`v0.1.127`，tag 指向单根提交 `69e12db`。
- 资产必须与本地文件**字节一致**，核对方式是 sha256（HAP 前缀 `80cf4670`、exe 前缀 `88f5e37e`）。改动了 Release 正文 ≠ 改动了资产；资产哈希不符就是事故。
- **PATCH 大坑**：对 Release PATCH `target_commitish` 会让它解绑 tag 变成 untagged/draft（按 tag 查询 404，未认证 API 查 releases 返回 `[]`，像被删了一样）。恢复：PATCH `tag_name` 回 `v0.1.127`，再 PATCH `draft: false`。改 tag/commit 绑定一律用 `tag_name` 字段。
- 查 Release 状态必须带 token（从 `~/.git-credentials` 读，不回显明文）；未认证 API 看不到 draft。

## 分卷传输

大文件经不支持大附件的通道传输时按三卷分卷，接收端用 `copy /b part1+part2+part3 out` 合并（Windows 原生）。合并后必须先对 sha256 再使用，禁止跳过校验直接安装/上传。

## 发布纪律

- 版本号必须诚实：产物内的版本字符串与 Release tag、README 一致才允许发。
- Release 正文不许出现未验证声明（under review、性能数字无出处等）。
- 发布后用 GitHub REST API 回读正文+资产哈希闭环，不以网页截图为凭。
