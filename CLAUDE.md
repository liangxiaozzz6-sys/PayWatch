# PayWatch - 跨境收款 AI 助手

## 项目概述
PayWatch 是一个跨境收款场景的 AI Agent，通过自然语言对话帮助用户管理跨境收款、查询余额、分析汇率、执行付款/提现等操作。支持飞书机器人接入，具备主动通知、语音输入、卡片交互等能力。

## 技术栈
- Python 3.12
- LLM: 通义千问 (qwen3.5-plus)，通过 OpenAI 兼容接口调用
- Web 框架: FastAPI (飞书 webhook + 连连 mock server)
- 数据库: MySQL (用户画像 + skill 沉淀 + 订阅管理)
- 支付网关: 连连支付 OpenAPI v2
- 定时任务: APScheduler (AsyncIOScheduler)
- 语音识别: 阿里云 Dashscope ASR

## 项目结构
```
agent/          - Agent 核心（对话管理、工具调用、流式输出、确认流程）
tools/          - 工具集（余额、汇率、交易、连连支付全系列、订阅管理）
  context.py    - 工具上下文（contextvars 传递 open_id）
prompt/         - System prompt 构建
memory/         - 对话记忆 + 用户画像（渐进式披露，per-user 隔离）
sedimentation/  - Skill 沉淀（每日自动挖掘 → MySQL 持久化 → 渐进式注入）
scheduler/      - 定时任务（APScheduler：汇率提醒、周报推送、skill 沉淀挖掘）
  engine.py     - 调度器生命周期管理
  jobs.py       - 汇率提醒定时检查
  weekly_report.py - 周报生成与推送
  sedimentation_job.py - 每日 02:00 skill 沉淀自动挖掘
data/           - 数据层（订阅表 CRUD）
webhook/        - 飞书机器人
  feishu_server.py    - Webhook 主服务 + 卡片按钮回调端点
  feishu_client.py    - 飞书 API 客户端（发卡片、更新卡片、下载资源）
  feishu_card.py      - 渐进式卡片模板（进度卡片、最终卡片）
  agent_pool.py       - Per-user Agent 实例池（TTL 淘汰 + 画像更新）
  audio_handler.py    - 语音消息处理（下载 + ASR 转文字）
  pending_ops.py      - 待确认操作存储（内存 + 5min TTL）
  action_card.py      - 确认按钮卡片模板
  card_action_handler.py - 按钮点击回调处理
  notification_card.py   - 主动通知卡片模板
  report_card.py         - 周报卡片模板
lianlian_mock/  - 连连支付 Mock Server（FastAPI，模拟全部接口）
lianlian/       - 连连支付 SDK（签名、加密、HTTP 客户端）
eval/           - 评估框架（cases.json + scorer）
observability/  - 可观测性（trace logger）
tests/          - 单元测试（289 cases）
```

## 关键设计决策
- **渐进式披露**: 用户画像和 skill 沉淀都只在 system prompt 注入轻量 label，LLM 按需通过工具获取详情
- **Skill 沉淀**: 从 trace 日志自动挖掘高频工具调用模式（每日 02:00），MySQL 持久化，confidence 评分决定生命周期
- **飞书接入**: 3 秒内 ACK + asyncio 后台处理，per-user Agent 实例池（TTL 淘汰），渐进式卡片更新
- **主动通知**: APScheduler 定时检查汇率/到账，触达阈值时主动推送飞书卡片；用户通过自然语言设置订阅
- **卡片按钮**: 付款/提现等危险操作（requires_confirmation=True）自动拦截，生成确认卡片，用户点击后执行
- **多用户隔离**: user_profile 按 open_id 隔离，每人独立画像；contextvars 传递 open_id 给工具层
- **语音输入**: 飞书语音消息 → Dashscope ASR 转文字 → 正常 Agent 流程
- **周报推送**: 每周一 9:00 自动生成收款周报，推送给订阅用户
- **评估**: superset 匹配（actual 包含 expected 即可，多余工具不扣分），action-agnostic 匹配

## 部署
```bash
docker compose up -d --build
```
- paywatch-feishu: 端口 8333（飞书 webhook）
- lianlian-mock: 端口 8222（内部通信，不对外暴露）

## 开发命令
```bash
python main.py              # CLI 交互模式
python run_feishu.py        # 飞书机器人（本地开发）
python -m pytest tests/     # 全部测试（289 cases）
python -m pytest tests/test_feishu.py       # 飞书相关测试
python -m pytest tests/test_enhancements.py # 增强功能测试
python eval/run_eval.py     # 运行评估
python -m sedimentation.miner  # 离线挖掘 skill
```

## 环境变量
见 .env.example，核心配置：
- QWEN_API_KEY: 通义千问 API Key（同时用于 ASR）
- FEISHU_*: 飞书机器人凭证
- DATA_PROVIDER: 数据源（lianlian/mock/mysql）
- ASR_ENABLED: 语音识别开关
- SEDIMENTATION_ENABLED: skill 沉淀开关
- LOG_ENABLED: trace 日志开关

## 数据库迁移
首次部署或升级时需执行：
```sql
-- 用户画像表添加 open_id 列（多用户隔离）
ALTER TABLE user_profile ADD COLUMN open_id VARCHAR(128) NOT NULL DEFAULT '__global__' AFTER id;
ALTER TABLE user_profile DROP INDEX uk_key;
ALTER TABLE user_profile ADD UNIQUE KEY uk_user_key (open_id, key_name);

-- 订阅表（主动通知 + 周报）
CREATE TABLE IF NOT EXISTS user_subscription (
    id INT AUTO_INCREMENT PRIMARY KEY,
    open_id VARCHAR(128) NOT NULL,
    sub_type VARCHAR(64) NOT NULL,
    config JSON NOT NULL DEFAULT '{}',
    enabled TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_sub_type (sub_type, enabled),
    INDEX idx_open_id (open_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```
