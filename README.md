# PayWatch

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-289%20passing-brightgreen.svg)](tests/)

跨境电商收款 AI Agent — 自然语言驱动付款、提现、虚拟卡、汇率管理全流程。

基于通义千问 + 连连支付 OpenAPI v2 构建，支持 CLI / 飞书机器人双入口，具备主动通知、语音输入、卡片确认、Skill 自动沉淀等能力。

## 核心亮点

- **Agent 化架构** — tools / memory / prompt / skills 四层解耦，工具自注册，支持热插拔扩展
- **渐进式画像披露** — system prompt 仅注入 key+label 索引，LLM 按需拉取详细值，token 开销可控
- **支付网关集成** — 连连 72+ 端点聚合为 13 个 Agent Tool，action 分发模式统一入口
- **Mock Server 全仿真** — FastAPI 模拟连连 OpenAPI v2 全量接口，RSA 签名验证 + 真实数据结构
- **卡片交互式确认** — 付款/提现等危险操作自动拦截，飞书卡片按钮点击执行，结果原地更新
- **Skill 沉淀自动化** — 每日 02:00 从 trace 日志挖掘高频模式，置信度评估后注入 system prompt
- **双触发画像更新** — 上下文自然覆盖短期偏好，LLM 定期总结长期画像持久化
- **真流式输出** — 工具决策非流式 + 最终回复真流式，步骤实时展示 + 逐字输出

## 架构

```
                        ┌─────────────────┐
                        │   用户入口      │
                        │  CLI / 飞书机器人 │
                        └────────┬────────┘
                                 │
                ┌────────────────▼────────────────┐
                │          Agent 核心             │
                │  (对话循环 + 流式 + 确认拦截)    │
                └──┬─────────┬─────────┬──────────┘
                   │         │         │
         ┌─────────▼──┐  ┌──▼────┐ ┌──▼──────┐
         │  Tools     │  │Memory │ │ Prompt  │
         │ 13 工具    │  │ 画像  │ │ 提示词  │
         └─────┬──────┘  └───────┘ └─────────┘
               │
       ┌───────▼────────┐
       │ DataProvider   │
       │ lianlian/mock  │
       └───────┬────────┘
               │
    ┌──────────▼──────────┐      ┌──────────────┐
    │ 连连支付 OpenAPI v2 │      │   MySQL      │
    │ (或 Mock Server)    │      │ 画像+订阅+Skill│
    └─────────────────────┘      └──────────────┘

    ┌──────────────────────────────────────────┐
    │       APScheduler 定时任务               │
    │  ├─ 汇率提醒 (5min)                      │
    │  ├─ 周报推送 (周一 09:00)                 │
    │  └─ Skill 沉淀挖掘 (每日 02:00)           │
    └──────────────────────────────────────────┘
```

## 功能演示

### CLI 对话

```
你> 我的 USD 余额多少？可用部分值多少人民币？
PayWatch> 查询余额... 查询实时汇率...
  USD 账户：可用 $12,580.50（约合 ¥91,050.35 @ 7.2375）
  在途 $3,200.00

你> 美元该结汇吗？
PayWatch> 分析结汇策略...
  当前 USD/CNY 7.2412，MA5 已上穿 MA20（金叉），高于 7 日均值 7.2057。
  建议分批结汇 60%（约 $7,500），预计到手 ¥54,309。
  剩余观望，若回落 7.20 以下再考虑。
```

### 飞书卡片确认

```
用户: 帮我提现 10000 美元到中国农行

[机器人卡片]
⚠️ 确认执行
┌──────────────────────────┐
│ 操作类型: 提现            │
│ 金额:    USD 10,000.00    │
│ 收款账户: ****1234 (CNY)  │
│ 汇率:    7.2350           │
│ 到账:    CNY 72,350.00    │
├──────────────────────────┤
│ [确认执行]    [取消]       │
└──────────────────────────┘

点击确认后卡片原地更新为:
✅ 提现已提交
  提现金额: USD 10,000.00
  汇率:     7.2350
  到账:     CNY 72,350.00
  状态:     处理中
```

## 快速开始

### Docker Compose（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/<your-username>/paywatch.git
cd paywatch

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，至少填入 QWEN_API_KEY 和数据库配置

# 3. 生成 RSA 密钥（连连支付签名需要）
mkdir -p keys
openssl genrsa -out keys/merchant_private.pem 2048
openssl rsa -in keys/merchant_private.pem -pubout -out keys/merchant_public.pem

# 4. 启动
docker compose up -d --build
```

启动后：
- `paywatch-feishu`: 端口 8333（飞书 webhook 入口）
- `lianlian-mock`: 端口 8222（连连 Mock Server，仅内部通信）

### 本地开发

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 .env
cp .env.example .env
# 编辑 .env，DATA_PROVIDER=mock 可以跳过连连配置

# 4. CLI 交互
python main.py

# 5. 飞书机器人（需要先配置 FEISHU_* 变量）
python run_feishu.py
```

## 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `QWEN_API_KEY` | ✅ | 通义千问 API Key（[申请入口](https://dashscope.aliyun.com)） |
| `DATA_PROVIDER` | ✅ | 数据源：`lianlian` / `mock` / `mysql` |
| `DB_*` | ⚠️ | `DATA_PROVIDER=mysql` 时需要 |
| `LIANLIAN_BASE_URL` | ⚠️ | 连连网关地址（默认指向 Mock Server） |
| `LIANLIAN_CLIENT_ID` / `CLIENT_SECRET` | ⚠️ | 连连商户凭证 |
| `LIANLIAN_PRIVATE_KEY_PATH` | ⚠️ | 商户私钥路径（Mock 模式可用占位） |
| `FEISHU_APP_ID` / `APP_SECRET` | ⚠️ | 飞书机器人凭证（不用飞书可留空） |
| `FEISHU_VERIFICATION_TOKEN` / `ENCRYPT_KEY` | ⚠️ | 飞书 webhook 加密配置 |
| `ASR_ENABLED` | 否 | 语音识别开关，默认 `true` |
| `SEDIMENTATION_ENABLED` | 否 | Skill 沉淀开关，默认 `true` |
| `LOG_ENABLED` | 否 | Trace 日志开关，默认 `false` |

完整变量见 [.env.example](.env.example)。

## 项目结构

```
paywatch/
├── agent/              # Agent 核心（对话循环、工具调用、流式输出、确认拦截）
├── tools/              # 13 个 Agent Tool（余额/汇率/交易 + 连连支付全系列）
├── prompt/             # 集中式提示词管理（tool_desc / card_text / messages）
├── memory/             # 对话记忆 + 用户画像（渐进式披露，per-user 隔离）
├── sedimentation/      # Skill 沉淀（trace 挖掘 → 置信度评估 → MySQL 持久化）
├── scheduler/          # APScheduler 定时任务（汇率提醒 / 周报 / Skill 挖掘）
├── data/               # DataProvider 抽象 + lianlian/mock/mysql 三种实现
├── webhook/            # 飞书机器人（webhook 主服务、卡片回调、Agent 池、语音）
├── lianlian/           # 连连支付 SDK（签名、加密、HTTP 客户端）
├── lianlian_mock/      # 连连 Mock Server（FastAPI，72+ 端点全仿真）
├── eval/               # 评估框架（cases.json + superset 匹配 scorer）
├── observability/      # Trace logger（JSONL 结构化日志）
├── tests/              # 289 个 pytest 用例（三层测试金字塔）
├── main.py             # CLI 入口
├── run_feishu.py       # 飞书机器人启动
├── docker-compose.yml  # 部署编排
└── .env.example        # 环境变量模板
```

## 开发指令

```bash
# 运行全部测试（289 cases）
python -m pytest tests/

# 运行特定测试文件
python -m pytest tests/test_feishu.py
python -m pytest tests/test_enhancements.py

# 运行评估
python eval/run_eval.py

# 手动触发 skill 挖掘
python -m sedimentation.miner

# CLI 交互模式
python main.py

# 飞书机器人本地开发
python run_feishu.py
```

## 技术栈

| 层 | 技术 |
|----|------|
| LLM | 通义千问 qwen3.5-plus（OpenAI 兼容接口） |
| 后端 | Python 3.12 |
| Web 框架 | FastAPI（飞书 webhook + 连连 Mock Server） |
| 数据库 | MySQL 8.0 |
| 支付网关 | 连连支付 OpenAPI v2（RSA-SHA256 签名） |
| HTTP 客户端 | httpx（连接池 + 指数退避重试） |
| 定时任务 | APScheduler（AsyncIOScheduler） |
| 语音识别 | 阿里云 Dashscope ASR |
| 测试 | pytest（289 用例，三层覆盖） |
| CLI | Rich（面板 / Markdown / 流式输出） |
| 部署 | Docker Compose |

## 文档

- [设计亮点详解](docs/HIGHLIGHTS.md) — 14 个核心设计决策的完整说明
- [更新日志](CHANGELOG.md) — 版本迭代记录
- [开发计划](DEVELOPMENT_PLAN.md) — Roadmap 与技术债务
- [Agent 指南](CLAUDE.md) — 项目架构速览（给 AI 助手看的）

## License

[MIT](LICENSE) © 2026 PayWatch Contributors
