# PayWatch 系统设计亮点

## 简略版（简历/面试用）

1. **Agent 化架构** — tools/memory/prompt/skills 四层解耦，工具自注册，支持热插拔扩展
2. **渐进式画像披露** — system prompt 仅注入 key+label 索引，LLM 按需获取详细值，节省 token 开销
3. **内部工具模式** — _fetch_profile 与业务工具并行执行但对用户不可见，零额外延迟实现个性化
4. **数据层抽象** — DataProvider 接口隔离存储实现，MySQL/Mock/LianLian API 一键切换，零代码改动
5. **真流式输出** — Generator 事件驱动，工具决策非流式 + 最终回复真流式，兼顾解析准确性与用户体验
6. **双触发画像更新** — 短期靠上下文自然覆盖，长期靠 LLM 定期总结持久化，演进式积累不丢失历史
7. **对话摘要压缩** — LLM 摘要 + 关键词兜底，滑动窗口保留近期上下文，支持无限轮次对话
8. **结汇策略引擎** — MA5/MA20 均线信号 + 目标汇率监测 + 分批模拟，量化辅助决策
9. **支付网关集成** — 72+ API 端点按业务域聚合为 13 个 Agent Tool，action 分发模式统一入口
10. **Mock Server 全仿真** — FastAPI 模拟连连 OpenAPI v2 全量接口，RSA 签名验证 + 真实数据结构
11. **端到端自动化测试** — 289 个 pytest 用例，覆盖 Mock Server / Agent Tool / DataProvider 三层
12. **卡片交互式确认** — 危险操作自动拦截 → 确认卡片 → 按钮回调 → 结果原地更新，全链路闭环
13. **提示词工程集中化** — 14+ 文件的硬编码文案统一收归 prompt 模块，支持一处修改全局生效
14. **Skill 沉淀自动化** — trace 日志采集 → 每日定时挖掘 → 置信度评估 → 渐进式注入 prompt，全程无人值守

---

## 细致版

### 1. Agent 化架构设计

**问题**：传统后端分层架构（Controller/Service/DAO）不适合 LLM Agent 场景，工具扩展需要改多处代码。

**方案**：
- 四层分离：tools（能力）、memory（记忆）、prompt（提示词工程）、skills（复合技能）
- 工具通过 `BaseTool` 的 `__init_subclass__` 自动注册，新增工具只需继承基类，无需修改注册表
- `to_function_schema()` 自动生成 OpenAI function calling 格式，工具定义即接口文档

**效果**：新增一个工具只需写一个文件，继承 BaseTool 并实现 execute 方法，系统自动发现并注册。

---

### 2. 渐进式画像披露（Progressive Disclosure）

**问题**：用户画像字段随业务增长不断膨胀，全量注入 system prompt 浪费 token 且稀释注意力。

**方案**：
- 第1次 LLM 调用：system prompt 仅包含 key+label 索引列表（7行，约100 token）
- LLM 根据用户问题判断需要哪些画像字段，调用 `_fetch_profile(keys=[...])` 获取详细值
- 详细值作为 tool result 注入第2次 LLM 调用（生成最终回复时）

**效果**：
- 画像字段从 7 个扩展到 50 个，prompt 开销仍可控（只多 50 行索引）
- LLM 自主决定"需要什么"，避免无关信息干扰回复质量

---

### 3. 内部工具模式（Hidden Tool Pattern）

**问题**：`_fetch_profile` 是系统内部行为，不应暴露给用户（用户不关心"正在获取画像"这个步骤）。

**方案**：
- `_fetch_profile` 注册为正常工具（LLM 可调用），但不加入 `TOOL_NAMES_CN` 展示映射
- `chat_stream` 中对 `_fetch_profile` 的 tool_call 跳过 step yield
- 执行结果正常注入 messages（LLM 能看到），但用户界面无感知

**效果**：用户看到的步骤是"查询汇率 → 分析策略 → 生成回复"，而非"获取画像 → 查询汇率 → ..."，体验更自然。

---

### 4. 数据层解耦（Provider Pattern）

**问题**：开发阶段无真实数据，生产环境需要 MySQL，未来可能接入 Redis/API，工具层不应关心数据来源。

**方案**：
- `DataProvider` 抽象基类定义统一接口（get_transactions/get_balances/get_exchange_rates）
- `MySQLProvider`、`MockProvider`、`LianLianProvider` 三种实现
- `LianLianProvider` 将连连 API 响应映射为内部数据模型（状态码转换、字段归一化）
- `config.py` 中 `DATA_PROVIDER = "mysql" | "mock" | "lianlian"` 一键切换
- 工具层只依赖 `from data import get_provider`，不直接导入具体实现

**效果**：切换数据源零代码改动，新增数据源只需实现 Provider 接口。

---

### 5. 支付网关集成（Action Dispatch Pattern）

**问题**：连连支付 OpenAPI v2 有 72+ 个端点，如果每个端点一个 Tool，LLM 的 function calling 列表会爆炸（token 开销 + 选择困难）。

**方案**：
- 按业务域聚合：72+ 端点 → 13 个 Tool（account/receiving/contacts/payer/beneficiary/payout/withdraw/estimate/payment/card/transaction/settlement）
- 每个 Tool 内部通过 `action` 枚举参数分发到具体 API 调用
- 统一错误处理：`LianLianAPIError` → 结构化错误 JSON，LLM 可理解并向用户解释
- 单例工厂模式：`get_lianlian_client()` 全局复用 HTTP 连接 + RSA 签名器

**效果**：
- LLM 只需从 19 个工具中选择（7 原有 + 12 连连），而非面对 72+ 个独立函数
- 新增 API 端点只需在对应 Tool 中加一个 elif 分支，无需注册新工具
- 工具描述自然分组，LLM 更容易理解"付款相关操作找 lianlian_payout"

---

### 6. Mock Server 全仿真测试

**问题**：依赖真实支付 API 开发效率低（网络延迟、配额限制、无法重复测试边界场景）。

**方案**：
- FastAPI 实现连连 OpenAPI v2 全量接口（16 个路由模块，72+ 端点）
- 完整的认证中间件：Basic Auth + LLPAY-Signature（RSA-SHA256）验证
- 真实数据结构：响应字段、嵌套对象、分页格式完全对齐官方文档
- 动态时间戳：交易记录使用相对时间（`time.time() - N * 86400`），避免测试因日期过期失败
- 路由优先级处理：固定路径（`/payer/list`）注册在参数路径（`/payer/{id}`）之前

**效果**：
- 本地开发零外部依赖，`pytest` 全部 289 个测试秒级完成
- Mock 数据覆盖所有业务场景：4 币种余额、5 笔交易、完整 KYC 流程、虚拟卡全生命周期
- 通过 `DATA_PROVIDER=lianlian` + `LIANLIAN_BASE_URL=http://localhost:8222/gateway/v2` 无缝切换

---

### 7. 端到端测试架构

**问题**：需要验证 Agent Tool → HTTP Client → Mock Server 全链路正确性，但不想启动真实服务器进程。

**方案**：
- 利用 FastAPI `TestClient`（基于 httpx）实现进程内 HTTP 模拟
- 自定义 `MockHTTPClient` 替换 `LianLianClient._http`，将请求路由到 TestClient
- 三层测试金字塔：
  - L1: Mock Server 接口测试（63 个）— 验证每个端点的请求/响应格式
  - L2: Agent Tool E2E 测试（58 个）— 验证工具参数解析 → API 调用 → 结果序列化
  - L3: DataProvider 测试（6 个）— 验证数据映射和过滤逻辑
- 与 pytest 完全兼容：class-based 组织，fixture 注入，`--tb=short` 快速定位

**效果**：单命令 `pytest tests/` 验证全系统，CI 友好，无外部依赖。

---

### 8. 真流式输出 + 步骤展示

**问题**：用户需要看到 Agent 的思考过程（在做什么），同时最终回复要逐字流式输出。但工具决策阶段需要完整 JSON 解析 tool_calls，不能流式。

**方案**：
- Generator 模式，yield 三种事件：`step`（步骤展示）、`token`（流式字符）、`done`（完成）
- 工具决策阶段：非流式调用 LLM（需要完整解析 tool_calls JSON）
- 最终回复阶段：真流式调用 LLM（`stream=True`），逐 token yield
- 步骤展示包含工具名称和参数：`查询实时汇率(USD/CNY)` 而非泛泛的"查询汇率"

**效果**：用户实时看到每一步在做什么 + 最终回复逐字输出，无假流式。

---

### 9. 双触发画像更新策略

**问题**：
- 纯关键词匹配提取粗糙，丢失用户表达的细节
- 每轮都调 LLM 更新画像成本太高
- 纯依赖会话结束触发可能永远不更新（用户不退出）

**方案**：
- **短期**：用户偏好信息在对话上下文中自然存在，LLM 回复时直接可见，无需额外提取
- **长期**：全局累计 10 轮触发 LLM 从对话历史中提取画像，写入 MySQL 持久化
- **兜底**：用户退出时（/quit 或 Ctrl+C）也触发一次
- **历史保留**：每次更新保留最近 3 个历史版本，支持画像演进回溯

**效果**：新信息即时可用（靠上下文），长期记忆定期沉淀（靠 LLM 总结），不丢失历史。

---

### 10. 对话摘要压缩

**问题**：对话超过 10 轮后 token 开销急剧增长，且早期对话信息密度低。

**方案**：
- 滑动窗口：保留最近 4 轮完整对话
- 超出部分用 LLM 压缩为 200 字以内的摘要
- 摘要累积拼接（多次压缩的摘要用 `---` 分隔）
- LLM 不可用时降级为关键词主题提取（兜底）

**效果**：支持无限轮次对话，token 开销恒定（摘要 + 最近 4 轮），关键信息不丢失。

---

### 11. 结汇策略引擎

**问题**：跨境卖家缺乏量化工具辅助结汇决策，凭感觉操作容易踏空。

**方案**：
- **MA 均线信号**：计算 MA5/MA20，金叉/死叉/中性三种信号
- **目标汇率监测**：对比用户设定的目标价，判断是否触达
- **分批模拟**：输入总金额和批次数，模拟不同汇率下的到手人民币
- 实时汇率接入 exchangerate-api，30 分钟缓存，历史数据本地存储

**效果**：从"感觉汇率还行就结了"升级为"MA5 上穿 MA20 + 高于 7 日均值 → 建议结汇 60%"。

---

### 12. 卡片交互式确认（Card Action Callback）

**问题**：付款/提现/锁汇等危险操作如果直接执行，误操作不可逆。传统方案是文字确认（"请回复Y确认"），体验差且不安全。

**方案**：
- 工具标记 `requires_confirmation = True`，Agent 检测到后自动拦截，不执行工具
- 生成飞书确认卡片：展示操作详情（金额、收款人、币种）+ 确认/取消按钮
- 待确认操作存入内存池（`pending_ops`），5 分钟 TTL 自动过期
- 用户点击按钮 → 飞书 POST 回调 → 解密事件 → 权限校验 → 执行工具 → 卡片原地更新为结果
- 响应格式 `{"card": {"type": "raw", "data": {...}}}` 实现原地替换，无需新发消息

**技术细节**：
- 6 种操作类型自动识别：withdraw / payout / lock_fx / card_apply / card_cancel / refund
- 按钮 value 双重 JSON 编码处理（飞书序列化特性）
- 执行结果按操作类型格式化：嵌套对象（conversion/fee）提取关键字段，状态码中文翻译
- 权限校验：`op.open_id != click_open_id` 时拒绝执行

**效果**：危险操作从"说完就执行"变为"确认卡片 → 一键执行 → 结果即时回显"，安全且直观。

---

### 13. 提示词工程集中化（Prompt Consolidation）

**问题**：文案散落在 14+ 个文件中（agent、webhook、tools、sedimentation），修改一个措辞需要全局搜索，国际化更是无从下手。

**方案**：
- `prompt/tool_desc.py`：所有工具的 description + parameters schema + TOOL_NAMES_CN 映射
- `prompt/card_text.py`：飞书卡片 UI 文案（50+ 常量：标题、按钮、footer、通知模板）
- `prompt/messages.py`：Agent 运行时消息（fallback、错误提示、进度文案）
- 各文件通过 `from prompt.xxx import YYY` 引用，不再硬编码

**效果**：
- 修改任何用户可见文案只需改一个文件
- 工具新增只需在 `tool_desc.py` 加一条记录，工具文件引用即可
- 为未来国际化（中/英切换）预留了清晰的替换点

---

### 14. Skill 沉淀自动化（Automated Skill Mining）

**问题**：skill 挖掘需要手动执行 CLI 命令，运维容易遗忘，新模式无法及时被系统学习。

**方案**：
- APScheduler CronTrigger 每日凌晨 2:00 自动触发挖掘任务
- 复用 `sedimentation/miner.py` + `evaluator.py` 全套逻辑
- 读取 `logs/trace_*.jsonl`（Docker 挂载持久化），无需额外配置
- 开关控制：`SEDIMENTATION_ENABLED=false` 可关闭，不影响其他定时任务

**完整自动化链路**：
```
用户对话 → TraceLogger 写入 trace 日志（实时）
    → 每日 02:00 定时挖掘（自动）
    → 置信度评估 + MySQL 持久化（自动）
    → 下次对话时 Agent 注入 active skills（自动）
```

**效果**：从"手动跑脚本"变为全程无人值守。系统持续从用户行为中学习高频模式，自动优化工具调用建议。

---

## 技术栈

| 层 | 技术 |
|----|------|
| LLM | 通义千问 qwen3.5-plus（OpenAI 兼容接口） |
| 数据库 | 阿里云 MySQL 8.0 |
| 后端 | Python 3.12 |
| 支付网关 | 连连支付 OpenAPI v2（RSA-SHA256 签名） |
| Mock Server | FastAPI + TestClient（72+ 端点全仿真） |
| HTTP 客户端 | httpx（连接池 + 指数退避重试） |
| 测试 | pytest（289 用例，三层覆盖） |
| CLI | Rich（面板/Markdown/流式输出） |
| 汇率 | exchangerate-api（实时）+ 本地 JSON（历史） |
| 架构模式 | Agent + Function Calling + Provider + Action Dispatch |
