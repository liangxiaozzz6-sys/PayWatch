# 更新日志

## v2.1.0 (2026-05-12) — 提示词整合 + 卡片交互优化

### 重构

#### 提示词集中管理
- 所有散落在 14+ 文件中的硬编码文案统一收归 `prompt/` 模块
- 新增 `prompt/card_text.py`：飞书卡片 UI 文案（标题、按钮、footer、通知模板）
- 新增 `prompt/messages.py`：Agent 运行时消息（fallback、错误提示、进度文案）
- 新增 `prompt/tool_desc.py`：所有工具的 description + parameters schema + TOOL_NAMES_CN
- 各工具文件、webhook 文件不再包含硬编码中文文案，统一从 prompt 模块导入

#### Skill 沉淀自动化
- 新增定时任务：每日凌晨 2:00 自动执行 skill 挖掘（原先需手动 `python -m sedimentation.cli`）
- 从 trace 日志提取高频工具调用模式 → 评估置信度 → 更新 MySQL
- 前提：`SEDIMENTATION_ENABLED=true` + `LOG_ENABLED=true`（.env.example 默认开启）

**涉及文件**: `scheduler/sedimentation_job.py`(新增), `scheduler/engine.py`

### 改进

#### 卡片按钮回调修复
- 修复点击确认/取消后卡片不更新的问题：响应格式改为 `{"card": {"type": "raw", "data": {...}}}`
- 修复按钮点击报错 200340：正确解析飞书加密事件结构 `event.operator.open_id`
- 修复 action_value 双重 JSON 编码导致的 `'str' object has no attribute 'get'` 错误
- 修复确认卡片显示"USD 0.00 / 未知"：映射实际参数名（withdraw_amount、source_amount 等）

#### 确认结果卡片可读化
- 点击确认后不再显示原始 JSON，改为结构化中文展示
- 6 种操作类型各有专属格式化：提现、付款、锁汇、虚拟卡申请、虚拟卡注销、退款
- 嵌套对象（conversion、fee）提取关键字段展示，状态码翻译为中文
- 示例：`✅ 提现已提交 → 提现金额: USD 10,000.00 / 汇率: 7.2350 / 到账: CNY 72,350.00`

#### 部署问题修复
- Mock Server 连接不再要求真实 RSA 密钥文件（`_MockSigner` 自动跳过签名）
- `rate_cache.json` 文件不存在时不再报错（try/except 兜底）

### 涉及文件

| 模块 | 文件 | 改动 |
|------|------|------|
| prompt | `card_text.py`, `messages.py`, `tool_desc.py` | 新建，集中所有文案 |
| webhook | `feishu_server.py` | 卡片回调响应格式修复 |
| webhook | `card_action_handler.py` | 结果格式化 + 双重JSON处理 |
| webhook | `action_card.py` | 确认卡片参数名映射 |
| webhook | `feishu_card.py` | 卡片加 config.wide_screen_mode |
| tools | 全部 12 个工具文件 | description/parameters 改为从 prompt.tool_desc 导入 |
| lianlian | `factory.py` | 新增 _MockSigner |
| data | `rate_provider.py` | 文件IO容错 |

---

## v2.0.0 (2026-05-11) — 增强功能版

本次更新将 PayWatch 从被动问答升级为主动服务，新增 5 大功能。

### 新功能

#### 1. 多用户画像隔离
- 用户画像按飞书 open_id 隔离，每人独立画像数据
- 使用 `contextvars` 在工具层传递用户身份，无需改动 BaseTool 接口
- Agent 实例池按 open_id 创建独立 Agent，TTL 到期时自动触发画像更新

**涉及文件**: `tools/context.py`(新增), `memory/user_profile.py`, `agent/agent.py`, `webhook/agent_pool.py`

#### 2. 主动通知（汇率提醒 / 大额到账）
- 用户通过自然语言设置提醒："USD/CNY 到 7.30 提醒我"
- APScheduler 定时检查（汇率 5min / 到账 10min），触达阈值主动推送飞书卡片
- 订阅数据持久化到 MySQL `user_subscription` 表
- 新增 `manage_subscription` 工具供 LLM 调用

**涉及文件**: `scheduler/`(新增), `data/subscription.py`(新增), `tools/subscribe.py`(新增), `webhook/notification_card.py`(新增)

#### 3. 周报推送
- 每周一 9:00 自动生成收款周报，推送给所有订阅用户
- 周报内容：本周收款总额、平台分布、汇率变化、智能建议
- 复用调度器和订阅表基础设施

**涉及文件**: `scheduler/weekly_report.py`(新增), `webhook/report_card.py`(新增)

#### 4. 卡片按钮交互（危险操作确认）
- 付款/提现等危险操作自动拦截，发送确认卡片而非直接执行
- 用户点击「确认执行」或「取消」按钮完成操作
- 待确认操作存储在内存中，5 分钟 TTL 自动过期
- 权限校验：只有发起人可以确认操作

**涉及文件**: `webhook/pending_ops.py`(新增), `webhook/action_card.py`(新增), `webhook/card_action_handler.py`(新增), `agent/agent.py`, `webhook/feishu_server.py`

**交互流程**:
```
用户: "帮我提现 5000 美元"
  → Agent 检测 requires_confirmation=True
  → 生成确认卡片（金额、收款账户、按钮）
  → 用户点击 [确认执行]
  → POST /webhook/feishu/card_action
  → 执行工具，更新卡片为结果
```

#### 5. 语音输入
- 支持飞书语音消息，自动转文字后走正常 Agent 流程
- 使用阿里云 Dashscope ASR（与 Qwen 共用 API Key）
- 支持中文语音识别，兼容飞书 Opus 音频格式

**涉及文件**: `webhook/audio_handler.py`(新增), `webhook/feishu_client.py`, `webhook/feishu_server.py`

---

### 改进

- Agent 输出 `max_tokens` 从默认值提升到 4096，解决回复截断问题
- 飞书卡片支持渐进式更新：发送初始卡片 → 每步更新 → 最终结果
- Agent 实例 TTL 到期时自动触发 `user_profile.update_from_conversation()`
- ProfileTool 使用 contextvars 获取 open_id，支持多用户场景

### 新增测试

- `tests/test_enhancements.py`: 20 个测试覆盖确认流程、待确认操作、卡片模板、订阅工具、工具上下文
- 全量测试: 289 cases 全部通过

### 数据库迁移

升级时需执行以下 SQL：
```sql
-- user_profile 表添加 open_id
ALTER TABLE user_profile ADD COLUMN open_id VARCHAR(128) NOT NULL DEFAULT '__global__' AFTER id;
ALTER TABLE user_profile DROP INDEX uk_key;
ALTER TABLE user_profile ADD UNIQUE KEY uk_user_key (open_id, key_name);

-- 新建 user_subscription 表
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

### 新增依赖

- `apscheduler>=3.10.0`

### 新增环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| ASR_ENABLED | true | 语音识别开关 |
| SEDIMENTATION_MIN_OBS | 5 | Skill 沉淀最小观测次数 |
| SEDIMENTATION_CONFIDENCE | 0.6 | Skill 沉淀置信度阈值 |
| SEDIMENTATION_MAX_SKILLS | 3 | Prompt 注入最大 skill 数 |
| LIANLIAN_TIMEOUT | 30 | 连连 API 超时(秒) |
| LIANLIAN_MAX_RETRIES | 3 | 连连 API 最大重试次数 |

---

## v1.0.0 — 基础版

- Agent 核心：ReAct 循环、工具调用、流式输出
- 连连支付全系列工具（账户、收款、付款、提现、虚拟卡等）
- 飞书机器人接入（webhook + 卡片消息）
- 用户画像（渐进式披露）
- Skill 沉淀（离线挖掘 + 渐进式注入）
- 可观测性（trace logger）
- 评估框架
- Docker 部署
