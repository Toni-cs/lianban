---
name: lianban-server-deploy
description: >-
  当任务是部署或运维 D:\Bot\lianban（Python + FastAPI 轻量服务端）、配置华为云依赖（RDS/DCS/ModelArts/Push Kit）、
  排查 /api/health 状态、跑配对 CLI 或验证降级链路时使用。涵盖：venv 启动步骤、全部环境变量与默认降级值、
  三端端口分配（桌面伴侣 8810/8811/8812、Python 服务 8814）、配对 CLI 与 lianban://pair 深链、
  全链路降级行为（数据库/缓存/模型/推送各自挂了会怎样）。
---

# lianban Python 服务端部署与运维

## 启动

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # 可留空，留空用默认值
python -m lianban
```

启动后：`/` 电脑端网页、`/control` 控制端网页、`/api/health` 自检（返回数据库、缓存、模型、推送、局域网地址的**实际状态**，不是配置回显）。

## 端口分配（排查冲突先看这里）

| 端口 | 归属 |
| --- | --- |
| 8810 / 8811 / 8812 | Electron 桌面端 companion 三端口 |
| 8814 | Python 服务端（与桌面端并存时改用） |

模拟器（QEMU NAT）访问宿主机一律用 `10.0.2.2`，不是 127.0.0.1 也不是局域网 IP；连通性用 `hdc shell "ping -c 2 10.0.2.2"` 验证。

## 配置与环境变量（全部可留空）

| 变量 | 作用 | 留空/失败行为 |
| --- | --- | --- |
| `DATABASE_URL` | 华为云 RDS MySQL 连接串 | 本机 sqlite `data/lianban.db` |
| `REDIS_URL` | 华为云 DCS Redis | 进程内存；`/api/health` 显示 `redis-unavailable` |
| `MODEL_BASE_URL` / `MODEL_API_KEY` / `MODEL_NAME` | ModelArts MaaS OpenAI 兼容地址 | 本地规则引擎接住对话 |
| `HUAWEI_SA_FILE` / `HUAWEI_PROJECT_ID` / `HUAWEI_PUSH_CATEGORY` / `HUAWEI_PUSH_TEST` | Push Kit 服务账号与项目 | 确认请求停在应用内收件箱 |

降级链铁律：任何一层依赖缺失都不能中断对话——这是验收项，不是容错彩蛋。

## 配对 CLI

`python -m lianban.pair`：打印六位配对码 + `lianban://pair?address=…&token=…&code=…&name=…` 深链。配对窗口 `data/pairing.json`，TTL 120 秒、兑换即删（单次有效）；兑换签发 `lianban_` 长期 token，DB 只存 SHA-256。

## 服务保活（Windows 实测）

powershell `Start-Process`（含 pythonw、RedirectStandardOutput）都会随 bash 会话退出而死；唯一可靠的是 bash 子 shell 后台：`(python -m lianban.main > data/server8814.log 2>&1 &)`。每次联调前 `netstat -ano | grep 8814` 确认存活。
