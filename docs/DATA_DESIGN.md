# PayWatch 数据建设文档

## 一、数据架构总览

```
┌─────────────────────────────────────────────────────┐
│                  Tools / Skills                       │
│          (只依赖 DataProvider 接口)                    │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              DataProvider (抽象接口)                   │
│   get_transactions / get_balances / get_exchange_rates│
└───────┬──────────────────────────────────┬──────────┘
        │                                  │
┌───────▼───────────┐          ┌───────────▼──────────┐
│   MockProvider    │          │    MySQLProvider      │
│  (内存模拟数据)    │          │  (阿里云 MySQL)       │
└───────────────────┘          └──────────────────────┘
```

切换方式：`config.py` 中设置 `DATA_PROVIDER = "mysql"` 或 `"mock"`，零代码改动。

---

## 二、数据模型设计

### 2.1 Transaction（收款交易记录）

**业务含义：** 跨境电商平台向卖家结算的每一笔打款记录。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| id | VARCHAR(32) PK | 交易唯一标识 | 对应连连支付的 merchant_transaction_id |
| platform | VARCHAR(32) | 来源平台 | 卖家通常多平台经营，需按平台维度分析 |
| store_name | VARCHAR(64) | 店铺名称 | 同一平台可能有多个店铺 |
| currency | VARCHAR(8) | 结算币种 | 不同平台/地区用不同币种结算 |
| amount | DECIMAL(12,2) | 原始金额 | 平台打出的总金额 |
| fee | DECIMAL(12,2) | 手续费 | 连连收取的服务费，卖家关注成本 |
| net_amount | DECIMAL(12,2) | 实际到账 | amount - fee，卖家真正拿到的钱 |
| status | VARCHAR(16) | 状态 | pending/arrived/abnormal，驱动告警逻辑 |
| order_count | INT | 关联订单数 | 一次结算可能包含多笔订单 |
| expected_date | DATETIME | 预计到账日 | 用于超期未到账告警 |
| actual_date | DATETIME | 实际到账日 | NULL 表示尚未到账 |

**索引设计：**
- `idx_platform` — 按平台筛选查询
- `idx_status` — 按状态筛选（告警检测高频查询 pending/abnormal）
- `idx_expected_date` — 按时间范围查询（最近 N 天）
- `idx_currency` — 按币种统计

**为什么这样设计：**
- 跨境电商的核心数据流就是"平台结算 → 连连到账"，这张表是整个系统的事实表
- `amount` 和 `net_amount` 分开存，而不是只存一个，因为手续费分析是独立需求
- `expected_date` + `actual_date` 双日期设计，支撑"超期未到账"告警场景
- status 用字符串而非数字，可读性优先（数据量不大，不需要极致性能优化）

---

### 2.2 WalletBalance（钱包余额）

**业务含义：** 卖家在连连支付各币种钱包的实时余额快照。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| currency | VARCHAR(8) UK | 币种 | 一个币种一行，唯一键 |
| available | DECIMAL(14,2) | 可用余额 | 可以立即结汇或提现的金额 |
| frozen | DECIMAL(14,2) | 冻结金额 | 因退款争议等原因被冻结 |
| pending | DECIMAL(14,2) | 在途资金 | 平台已打款但尚未入账 |

**为什么这样设计：**
- 连连钱包的资金有三种状态（可用/冻结/在途），对应卖家最关心的三个问题："我能用多少"、"被扣了多少"、"还有多少在路上"
- 用 UNIQUE KEY 保证每个币种只有一行，更新时用 REPLACE 或 UPDATE
- 不存历史余额（如需要可通过 transactions 反推），保持表简洁

---

### 2.3 ExchangeRate（汇率历史）

**业务含义：** 各货币对的汇率时序数据，支撑趋势分析和结汇决策。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| currency_pair | VARCHAR(16) | 货币对 | 如 USD/CNY，标准金融格式 |
| rate | DECIMAL(10,4) | 汇率 | 4 位小数，满足汇率精度 |
| trend | VARCHAR(8) | 趋势方向 | up/down/stable，预计算避免每次查询时计算 |
| source | VARCHAR(16) | 数据来源 | api/manual，区分真实数据和手动录入 |
| recorded_at | DATETIME | 记录时间 | 时序数据的时间戳 |

**索引设计：**
- `idx_pair_time (currency_pair, recorded_at)` — 联合索引，支撑"某货币对最近 N 天汇率"的高频查询

**为什么这样设计：**
- 这是时序数据，每次获取汇率都追加一行（不是更新），保留完整历史
- 联合索引覆盖最常见的查询模式：`WHERE currency_pair = ? ORDER BY recorded_at DESC`
- `trend` 字段预计算存储，避免每次查询都要拉历史数据做对比
- 查询最新汇率时用 `GROUP BY + MAX(recorded_at)` 子查询

---

### 2.4 ExchangeRecord（结汇记录）

**业务含义：** 卖家每次将外币兑换为人民币的操作记录。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| id | VARCHAR(32) PK | 结汇单号 | 对应连连的结汇订单 ID |
| from_currency | VARCHAR(8) | 源币种 | 卖出的外币 |
| to_currency | VARCHAR(8) | 目标币种 | 通常为 CNY |
| amount | DECIMAL(12,2) | 结汇金额 | 外币金额 |
| rate | DECIMAL(10,4) | 成交汇率 | 实际成交的汇率 |
| cny_amount | DECIMAL(12,2) | 到手人民币 | amount × rate |
| status | VARCHAR(16) | 状态 | 结汇也有处理中/完成状态 |

**为什么这样设计：**
- 结汇是卖家的核心操作，需要完整记录用于复盘（"上次 7.25 结的，这次 7.20 亏了"）
- `rate` 和 `cny_amount` 都存，虽然有冗余，但避免浮点计算误差，且查询时不需要再算
- 历史结汇记录支撑"结汇策略引擎"的个性化建议（分析用户的结汇习惯）

---

### 2.5 UserProfile（用户配置）

**业务含义：** 存储用户的偏好设置和画像信息。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| key_name | VARCHAR(64) UK | 配置键 | 如 preferred_currencies、target_rates |
| value_text | TEXT | 配置值 | JSON 格式，灵活存储各种结构 |

**为什么这样设计：**
- 用户画像字段会不断扩展（新增关注平台、结汇偏好、店铺规模等），KV 结构避免频繁 ALTER TABLE
- value 用 JSON 存储，一个 key 可以存复杂结构（如 target_rates: {"USD/CNY": 7.30, "EUR/CNY": 8.00}）
- 当前阶段用户量为 1，不需要 user_id 字段，后续多用户时加即可

---

### 2.6 Alerts（告警记录）

**业务含义：** 系统检测到的异常事件记录。

| 字段 | 类型 | 说明 | 设计原因 |
|------|------|------|----------|
| type | VARCHAR(32) | 告警类型 | abnormal_transaction / overdue_payment / amount_deviation |
| severity | VARCHAR(8) | 严重程度 | high/medium/low，决定展示优先级 |
| message | TEXT | 告警描述 | 人类可读的描述文本 |
| transaction_id | VARCHAR(32) | 关联交易 | 可追溯到具体交易 |
| is_read | TINYINT | 是否已读 | 支持"未读告警"功能 |

**为什么这样设计：**
- 告警需要持久化，不能只在内存中（用户下次登录还能看到未处理的告警）
- `is_read` 支持告警消费确认，避免重复提醒
- `transaction_id` 关联到具体交易，用户追问时可以定位上下文

---

## 三、数据层解耦设计

### 为什么要解耦

| 问题 | 解决方案 |
|------|----------|
| 开发阶段没有真实数据 | MockProvider 提供模拟数据 |
| 生产环境需要持久化 | MySQLProvider 读写数据库 |
| 后续可能换数据源（Redis/API） | 只需新增 Provider 实现 |
| Tools 不应关心数据从哪来 | 依赖抽象接口，不依赖具体实现 |

### DataProvider 接口

```python
class DataProvider(ABC):
    def get_transactions(self, days, platform, status) -> list[Transaction]
    def get_balances(self, currency) -> list[WalletBalance]
    def get_exchange_rates(self, pair) -> list[ExchangeRate]
    def get_today_transactions(self) -> list[Transaction]
```

### 切换方式

```python
# config.py
DATA_PROVIDER = "mysql"   # 使用 MySQL
DATA_PROVIDER = "mock"    # 使用内存 Mock
```

---

## 四、数据流向

```
外部数据源                    数据库                      应用层
─────────────────────────────────────────────────────────────────

连连支付 API ──→ transactions ──→ TransactionsTool ──→ Agent
(未来对接)       wallet_balances    BalanceTool         ↓
                                   AlertTool          LLM
                                                      ↓
汇率 API ─────→ exchange_rates ──→ ExchangeRateTool   用户
(已对接)                            ExchangeStrategy

用户对话 ─────→ user_profile ───→ Memory 系统 ──→ System Prompt
               alerts              (注入上下文)
```

---

## 五、后续演进方向

1. **多用户支持** — 所有表加 `user_id` 字段，Provider 接口加 user 参数
2. **数据同步** — 新增定时任务从连连 API 拉取真实交易数据写入 transactions
3. **余额快照历史** — 新增 `balance_snapshots` 表，定时记录余额变化
4. **汇率高频采集** — 每 30 分钟写入 exchange_rates，积累趋势分析数据
5. **读写分离** — 如果查询量大，Provider 可以切换为读从库
