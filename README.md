<div align="center">

# 联伴 · Lianban

**跑在你自己电脑上的 AI 队友平台**

*每个 Bot 都有工位：浏览器＋文件系统＋终端。它用你已登录的应用端到端跑完多步骤任务，只在发送、付款、删除等需要拍板的时刻，回到你的手机上等你一个决定。*

[快速部署](#-快速部署) · [核心创新](#核心创新) · [系统架构](#系统架构) · [华为技术](#华为技术使用清单) · [CodeArts 开发](#用华为云码道-codearts-代码智能体开发)

</div>

<p align="center">
  <img src="https://img.shields.io/badge/HarmonyOS-API_12-lightgrey?style=flat-square&labelColor=0A59F7" alt="HarmonyOS API 12">
  <img src="https://img.shields.io/badge/ArkTS-lightgrey?style=flat-square&labelColor=0EA5E9" alt="ArkTS">
  <img src="https://img.shields.io/badge/Push_Kit-REST_v3-lightgrey?style=flat-square&labelColor=C31EAA" alt="Push Kit">
  <img src="https://img.shields.io/badge/ModelArts-MaaS-lightgrey?style=flat-square&labelColor=FF6A00" alt="ModelArts MaaS">
  <img src="https://img.shields.io/badge/华为云-RDS_·_DCS-lightgrey?style=flat-square&labelColor=C40000" alt="华为云 RDS DCS">
  <img src="https://img.shields.io/badge/CodeArts-代码智能体-lightgrey?style=flat-square&labelColor=2563EB" alt="CodeArts 代码智能体">
  <img src="https://img.shields.io/badge/Apache2.0-license-lightgrey?style=flat-square&labelColor=007EC6" alt="Apache2.0 license">
</p>

---

## 为什么是联伴

AI 智能体正在获得操作真实电脑的能力，而整个行业给出的答案只有两种：**要么把能力关进沙箱，让它什么都干不了；要么赌它不犯错，出事再兜底。**

联伴给出了第三条路——

> **把决定权还给人类，把执行力留给智能体。**

### 它怎么干活

1. **自己的电脑，自己的账号。** 每个 Bot 跑在你的本地机器上——浏览器＋文件系统＋终端就是它的工位。它登录你已经在用的应用和网站，端到端跑完多步骤任务；你合上屏幕它照跑，只在发送、付款、删除等**不可逆**的事上回来找你审批。
2. **像同事一样派活。** 文字、语音交代一句就行——不搭工作流、不写编排脚本。你说目标，它自己拆步骤。
3. **看一遍就学会。** 演示一遍流程，它就存成技能（skill）或例行任务（routine）定时复用；名字、岗位、偏好和历史上下文长期累积，越用越懂你。
4. **从单个助手到智能体组织。** 多个 Bot 可并行、互相交接，由管理 Bot（幕僚长）统一统筹——竞争单位从「模型有多聪明」，变成「能不能稳定地拆解、执行、回传、复盘」。

而这一切的地基，是一道跨设备的安全闸门。这不是又一个带审批功能的聊天框，而是一次结构性的权力重构：

| 传统的「安全智能体」 | 联伴 |
| --- | --- |
| 提示词约束，可被绕过 | 协议约束，代码层面无旁路 |
| 同设备弹窗，AI 触手可及 | 跨设备闸门，物理隔离 |
| 全局开关，一刀切 | 按「队友 × 动作类别」逐级累积授权 |
| 出错后止损 | 高危动作根本无法自主执行 |

## 平台能力

联伴按职责创建多个「队友」（bot），各自分管一类事，由幕僚长统筹交接；同一回合对话在手机、电脑、网页三端保持一致。这一版交付：

- **多队友协作**——按职责配置的 bot 各管一摊，幕僚长统一分派与交接
- **跨设备审批**——确认卡片推到手机，同意、拒绝，或直接回答改写这一步
- **技能与例行任务**——演示一遍就存成 skill / routine，定时复用，无需重复交代
- **文字 / 语音派活**——交代一句就开工，不用搭工作流
- **分级记忆授权**——低危动作点一次「始终允许」，从此顺畅放行；高危动作永远逐次确认
- **长期记忆**——名字、岗位、偏好和历史上下文持续累积
- **随时打断**——手机可请求中断当前一轮，人在回路不只在审批时
- **扫码即连**——六位配对码或扫码连接，两分钟有效、用一次作废

## 核心创新

1. **跨设备授权闸门（核心专利级设计）。** 高危动作的最终决定权被物理迁移到另一台设备：智能体永远拿不到不可逆动作的执行权。这不是拦截后放行，而是**结构性移除**——代码里不存在绕过的路径。
2. **「动作类别 × 队友」分级授权。** 授权粒度不是全局开关，而是按队友、按类别分别累积——安全与效率第一次不必二选一。
3. **协议先行，三套实现。** 伴侣协议（六位码配对 → 长期设备令牌 → Bearer 鉴权 → SSE 推送）独立于具体实现：Electron 桌面端、鸿蒙原生端、Python 轻量服务端是同一协议下的三个实现，可互换、可对照。
4. **端侧安全闭环。** 手机端用系统 CryptoArchitectureKit 实现 HPKE 标准加密，令牌经 ArkData 本地持久化；工作区沙箱限制电脑端能力边界。
5. **全链路降级。** 远程模型连不上，本地规则引擎接住对话；Redis 连不上降级进程内存；Push Kit 未打通时确认请求停在应用收件箱。任何一层依赖缺失，对话都不会中断。

## 系统架构

```mermaid
flowchart LR
    subgraph phone["HarmonyOS 手机端（ArkTS · API 12 · 零三方库）"]
        UI["ArkUI 主控台：对话与审批卡片"]
        SSE["SseClient：手写 SSE 逐帧解析"]
        SEC["PhoneSecret：HPKE 端到端加密"]
    end
    subgraph server["服务端（Python + FastAPI）"]
        API["伴侣协议 API"]
        ENG["回合执行引擎"]
    end
    subgraph cloud["华为云"]
        MAAS["ModelArts MaaS：大模型推理"]
        PUSH["Push Kit：PS256 JWT + REST v3"]
        RDS[("RDS MySQL")]
        DCS[("DCS Redis")]
    end
    subgraph desktop["Windows 电脑端（Electron）"]
        ZH["桌面伴侣 zhilian/"]
        WS["工作区沙箱"]
    end
    UI -->|"HTTPS 配对 / 审批"| API
    SSE -.->|"Bearer + SSE 事件流"| API
    API --> ENG
    ENG --> MAAS
    ENG -->|"确认卡片推送"| PUSH
    PUSH -.->|"推送未打通时降级：应用内收件箱"| UI
    server -.->|"SQLAlchemy / cache.py"| RDS
    server -.->|"SQLAlchemy / cache.py"| DCS
    ZH --> WS
```

配对成功后，手机与服务端之间以长期设备令牌做 Bearer 鉴权，对话与审批事件经 SSE 实时推送；推送通道未打通时确认请求自动降级到应用内收件箱。

## 华为技术使用清单

| 华为技术 | 用在哪里 | 实现 | 深度 |
| --- | --- | --- | --- |
| HarmonyOS API 12 + ArkTS | `harmony/` 客户端全部 11 个 `.ets`，**零三方依赖** | ArkUI 主控台、配对页、会话持久化 | 深度集成 |
| NetworkKit（TCP/TLS Socket） | [SseClient.ets](harmony/entry/src/main/ets/core/SseClient.ets) | 手写 SSE：逐帧解码、退避重连（1s→30s）、`Last-Event-ID` 续传、手写 UTF-8 解码 | 深度集成 |
| CryptoArchitectureKit | [PhoneSecret.ets](harmony/entry/src/main/ets/api/PhoneSecret.ets) | HPKE v1（RFC 9180）：ECDH P-256 密钥协商、HKDF-SHA256、AES-256-GCM，AAD 绑定设备/bot/消息 | 深度集成 |
| Scan Kit | 配对页扫码连接 | PairingScreen | 标准集成 |
| ArkData | 令牌与会话持久化 | Session preferences | 标准集成 |
| Push Kit | 服务端 [huawei.py](lianban/huawei.py) | 服务账号签发 PS256 JWT 直连鉴权 + REST v3 推送，分批 ≤10 token；**端侧 token 上报进行中，当前走应用内收件箱降级** | 服务端已实现 |
| ModelArts / MaaS | [engine.py](lianban/engine.py) | OpenAI 兼容地址接入大模型推理，模型不可用时降级本地规则引擎 | 标准集成 |
| 华为云 RDS for MySQL | [config.py](lianban/config.py) | `DATABASE_URL`，留空降级本机 sqlite | 仅配置 |
| 华为云 DCS Redis | [cache.py](lianban/cache.py) | `REDIS_URL`，连不上自动降级进程内存 | 仅配置 |
| DevEco 工具链 | [scripts/](scripts/) | hdc + uitest 驱动模拟器自动配对；签名材料链与 hvigor 构建 | 深度集成 |

## 用华为云码道 CodeArts 代码智能体开发

本作品全程使用华为云码道 CodeArts 代码智能体辅助完成：

| 环节 | 做法 |
| --- | --- |
| 需求理解 | 用智能体拆解「跨设备授权」协议与三端边界，明确每端职责 |
| 代码生成 | 生成 ArkTS 页面骨架、FastAPI 路由、Electron 组件，再人工收敛 |
| 项目构建 | 以 Skills 固化构建命令、测试规范与发布流程，保证可复现 |
| 问题修复 | 定位 SSE 断连、HPKE 加密参数、打包脚本缺导入等缺陷 |
| 部署上线 | 辅助完成打包、Release 发布与资产哈希校验闭环 |

**仓库内可查的智能体使用痕迹**：[.codeartsdoer/](.codeartsdoer/) 目录随代码开源——4 个 Skills（桌面端开发、服务端部署、发布链路、品牌与格式守卫）、4 个专属 Agent（dev / guard / release / ops）与 MCP 配置，由开发过程沉淀而成，可复现本项目从想法到应用的完整路径。

## 量化指标

均为源码可验证或实测数据：

| 类别 | 指标 |
| --- | --- |
| 代码规模 | 全项目 3707 个源码文件、约 73 万行（含测试）；鸿蒙手机端 11 个 `.ets` 共 4341 行，零三方依赖 |
| 质量 | 核心测试套件 85 项（81 通过 / 4 按设计跳过），覆盖备份加密、i18n 术语守卫、协议文档校验等关键路径 |
| 安全 | 不可逆动作 100% 经跨设备确认卡片后执行（结构性保证，无旁路）；配对码 2 分钟有效且一次性；路径校验拦截绝对路径、盘符与 `..`；命令执行 8 秒超时 |
| 韧性 | SSE 断线 1s→30s 指数退避重连 + `Last-Event-ID` 续传；模型 / 缓存 / 推送任一依赖缺失自动降级，对话零中断 |

## 🚀 快速部署

三部分可独立部署：鸿蒙手机端、Windows 电脑端、Python 服务端。手机默认连电脑端（8810），也可以改连 Python 服务端（8814）。

### 第一版安装包

| 文件 | 用在哪里 |
| --- | --- |
| [lianban-windows-setup.exe](https://github.com/Toni-cs/lianban/releases/download/v0.1.127/lianban-windows-setup.exe)（245.7 MB，发布页单文件） | Windows 桌面端。双击安装，第一次打开系统可能提示发布者未知。备用：仓库内三卷分装（[release-assets/](release-assets/)），合并后与原包逐字节一致——`copy /b lianban-setup-0.1.127.exe.part1+lianban-setup-0.1.127.exe.part2+lianban-setup-0.1.127.exe.part3 lianban-setup-0.1.127.exe` |
| [lianban-harmony.hap](https://github.com/Toni-cs/lianban/releases/download/v0.1.127/lianban-harmony.hap) | 鸿蒙客户端。调试签名，用 DevEco 预览器安装；真机要先把设备标识写进描述文件再重新签名（材料见 `harmony/sign/`）。 |

### 跑 Python 服务端

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # 按需改，不改也能跑
python -m lianban
```

启动后：`/` 电脑端网页、`/control` 控制端网页、`/api/health` 自检（返回数据库、缓存、模型、推送、局域网地址的实际状态）。

### 配置

配置读环境变量，也可以写进根目录 `.env`。全部可以留空，留空就用括号里的默认值。

| 变量 | 作用 |
| --- | --- |
| `DATABASE_URL` | 华为云 RDS MySQL 连接串。默认本机 sqlite `data/lianban.db` |
| `REDIS_URL` | 华为云 DCS Redis。留空用进程内存；连不上自动降级，`/api/health` 显示 `redis-unavailable` |
| `MODEL_BASE_URL` / `MODEL_API_KEY` / `MODEL_NAME` | 华为云 ModelArts / MaaS 的 OpenAI 兼容地址。两个都填了才走远程模型 |
| `HUAWEI_SA_FILE` / `HUAWEI_PROJECT_ID` / `HUAWEI_PUSH_CATEGORY` / `HUAWEI_PUSH_TEST` | 鸿蒙 Push Kit 服务账号与项目 ID。不填也能用，确认请求停在应用收件箱 |
| `COMPUTER_DIR` | 电脑工作区。默认 `data/computer` |
| `HOST` / `PORT` | 监听地址与端口。代码默认 `0.0.0.0:8814` |

### 手机连电脑

电脑端开着，在「设置 → 远程访问 → 安全的 HTTPS 配对 → 配对设备」开启配对。把页面上的**六位数字**和电脑地址填进手机的「其他连接方式 → 手动输入地址」（也可以用扫码）。不要填「生成配对码」里的字母码。

配对窗口两分钟内有效，用一次就作废。手机和电脑要能互相访问到这个地址；把 Wi-Fi 设为专用网络后，附近发现和局域网连接更稳定。

Python 服务端也可以用命令行开配对窗口：

```powershell
python -m lianban.pair
```

它会打印电脑名、局域网地址、六位配对码和配对链接。这个接口只接受电脑本机调用。

鸿蒙客户端默认连 `8810`（桌面端）；配对页手动填地址时可改端口连 Python 服务端（`8814`）。两个配对脚本对应这两条路：

- `python scripts/auto_pair.py` —— 配对到 Python 服务端（`10.0.2.2:8814`，模拟器视角的宿主机）
- `python scripts/auto_pair_lianban.py <六位码>` —— 配对到桌面端（`10.0.2.2:8810`），保留已配对电脑的基础上添加另一台

两个脚本都靠 `hdc` 驱动模拟器界面，`HDC` 路径和落盘位置写在脚本开头，换机器要改。

## 安全边界

队友只能在工作区里动手，路径校验挡掉绝对路径、盘符和 `..`，出不了工作区。

| 动作 | 要不要手机同意 | 限制 |
| --- | --- | --- |
| 列出文件 | 不用，直接执行 | 最多 200 个 |
| 读文件 | 不用，直接执行 | 截断到 8000 字 |
| 写文件 | **要** | 只能写 `txt`、`md`、`py`、`json`、`csv`；内容不超过 20000 字 |
| 运行程序 | **要** | 只接受 `python`/`py` 的 `--version`，或工作区里不带路径分隔符的 `.py`；命令里不能带管道、重定向等字符；8 秒超时，输出截断到 4000 字 |

同一类动作点过「始终允许」之后不再单独确认，这个名单按队友分别存。

## 接口

Python 服务端开两组接口，都挂在 `/api` 下。

伴侣协议（鸿蒙客户端用，除配对和自检外都要 `Authorization: Bearer {token}`）：

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| `POST` | `/pair` | 用六位码或配对 token 换长期设备令牌 |
| `GET` | `/pair/open` | 在电脑本机开启配对窗口 |
| `GET` | `/companion/endpoints` | 服务端地址列表 |
| `GET` | `/bots` | 队友列表，带最近消息 |
| `GET` | `/threads/{threadId}/messages` | 按游标翻页拉历史 |
| `POST` | `/bots/{botId}/messages` | 发一条消息，后台跑这一轮，立即返回 |
| `POST` | `/bots/{botId}/respond` | 处理确认卡片：`allow` / `deny` / `answer` |
| `POST` | `/bots/{botId}/always-allow` | 把一类动作加进始终允许 |
| `POST` | `/bots/{botId}/read` | 标记已读 |
| `POST` | `/bots/{botId}/interrupt` | 请求中断当前这一轮 |
| `GET` | `/events` | SSE 事件流，15 秒一次心跳 |

旧网页端点（`web/` 用，设计上不带鉴权）：`/bots`、`/bots/{botId}/messages`、`/bots/{botId}/memories`、`/approvals`、`/approvals/{id}/decision`、`/app/register`、`/app/devices`、`/app/inbox`、`/computer`、`/computer/file`、`/health`。

<details>
<summary><strong>功能边界（鸿蒙客户端独有接口）</strong></summary>

鸿蒙客户端还会调用几个桌面端独有的接口，Python 服务端目前没有实现：`/bots/{botId}/tasks`、`/bots/{botId}/secret-cards/…`、`/bots/{botId}/sign-in-cards/…`、`DELETE /companion/self`（断开这台设备）。配对、看对话、发消息、处理确认卡片、SSE 实时推送这条主链路是齐的。

</details>

## 项目结构

```
├── harmony/            # HarmonyOS 手机端（ArkTS，API 12）
│   ├── entry/          #   应用本体：主控台、配对、SSE、HPKE 加密
│   └── sign/           #   签名材料（p12 / p7b / 证书链 / prepare.py）
├── zhilian/            # Windows 电脑端（Electron + React + TypeScript）
│   ├── electron/       #   主进程：窗口、托盘、备份、升级
│   ├── src/            #   渲染层：对话 UI、设置、队友管理
│   ├── server/         #   内置服务端与驱动（含测试）
│   ├── companion/      #   伴侣协议 sidecar
│   └── scripts/        #   构建、测试、打包脚本
├── lianban/            # Python 轻量服务端（FastAPI，可独立部署）
├── scripts/            #   跨端脚本：模拟器自动配对等
├── release-assets/     # 安装包三卷分装（与发布页逐字节一致）
├── docs/               # 需求文档与技术设计说明书
└── .codeartsdoer/      # CodeArts 智能体 Skills / Agents / MCP 配置
```

## 开源镜像

- GitHub：[Toni-cs/lianban](https://github.com/Toni-cs/lianban)（本仓库）
- GitCode：[dot_faker/lianban](https://gitcode.com/dot_faker/lianban)（同历史镜像）

## 许可

本仓库使用 [Apache License 2.0](LICENSE)。

---

<div align="center">

**联伴 · Lianban** —— 执行力交给智能体，决定权留给人类。

</div>
