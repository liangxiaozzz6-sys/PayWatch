"""Agent 运行时消息常量"""

# Agent fallback
FALLBACK_REPLY = "抱歉，我没有理解你的意思。你可以试试：查余额、看汇率、生成报表，或者告诉我你想了解什么？"
TOOL_NOT_FOUND = "错误：未找到工具 {name}"
CONFIRMATION_PENDING_MSG = "操作需要用户确认，已发送确认卡片，等待用户点击按钮。"
CONFIRMATION_REPLY = "已为你生成操作确认卡片，请点击按钮确认或取消。"

# 进度事件
STEP_THINKING = "正在理解你的问题..."
STEP_GENERATING = "正在生成回复..."

# 工具响应消息
PROFILE_NO_DATA = "暂无相关画像数据"
SUBSCRIBE_NO_SUBS = "当前没有任何订阅"
SUBSCRIBE_NEED_TYPE = "需要指定 sub_type"
SUBSCRIBE_SUCCESS = "订阅成功"
SUBSCRIBE_REMOVED = "已取消 {count} 个订阅"
SUBSCRIBE_UNKNOWN_ACTION = "未知操作: {action}"
BALANCE_NOT_FOUND = "未找到 {currency} 的余额信息"
ALERT_ALL_CLEAR = "近期无异常，一切正常"
SKILL_NOT_FOUND = "未找到匹配的操作模式"

# Sedimentation 注入
SKILL_SECTION_TITLE = "## 已沉淀的操作模式"
SKILL_SECTION_INTRO = "以下是系统从历史对话中沉淀的高频操作模式。当用户意图匹配时，调用 _fetch_skill 获取推荐的工具调用顺序："

# 连连通用错误
LIANLIAN_UNKNOWN_ACTION = "未知操作: {action}"
LIANLIAN_API_ERROR = "API错误: {message}"
LIANLIAN_SERVICE_ERROR = "连连服务异常: {error}"
