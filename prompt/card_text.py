"""飞书卡片 UI 文案常量"""

# 通用
CARD_FOOTER = "{bot_name} · 跨境收款助手"
CARD_FOOTER_TTL = "{bot_name} · 跨境收款助手 | 5分钟内有效"

# 进度卡片
PROGRESS_SECTION_TITLE = "**处理步骤**"
PROGRESS_THINKING = "⏳ 正在理解你的问题..."
PROGRESS_GENERATING = "正在生成回复"
PROGRESS_DONE = "处理完成"

# 错误卡片
ERROR_PREFIX = "⚠️ 处理出错：{error_msg}"

# 确认卡片
CONFIRM_WITHDRAW_TITLE = "确认提现操作"
CONFIRM_PAYOUT_TITLE = "确认付款操作"
CONFIRM_LOCK_FX_TITLE = "确认锁汇操作"
CONFIRM_CARD_APPLY_TITLE = "确认申请虚拟卡"
CONFIRM_CARD_CANCEL_TITLE = "确认注销虚拟卡"
CONFIRM_REFUND_TITLE = "确认退款操作"
CONFIRM_DEFAULT_TITLE = "确认操作"
CONFIRM_BTN_OK = "确认执行"
CONFIRM_BTN_CANCEL = "取消"
CONFIRM_AMOUNT = "**金额**: {currency} {amount:,.2f}"
CONFIRM_ACCOUNT = "**收款账户**: {account_name}"
CONFIRM_BENEFICIARY = "**收款人**: {beneficiary_name}"
CONFIRM_DEFAULT_UNKNOWN = "未知"

# 通知卡片
ALERT_RATE_TITLE = "📈 汇率提醒"
ALERT_RATE_REACHED = "已达到 {threshold:.4f}"
ALERT_RATE_DROPPED = "已跌至 {threshold:.4f}"
ALERT_RATE_CONTENT = "**{pair}** 当前汇率 **{current_rate:.4f}**，{desc}"
ALERT_DEPOSIT_TITLE = "💰 大额到账提醒"
ALERT_DEPOSIT_CONTENT = "**{platform}** 到账 **{currency} {amount:,.2f}**"

# 周报卡片
REPORT_TITLE = "PayWatch 周报 | {week_start} ~ {week_end}"
REPORT_TOTAL = "**本周收款总额**: ¥{total_cny:,.2f}（{total_txn} 笔）"
REPORT_PLATFORM_HEADER = "**平台分布**"
REPORT_RATE_HEADER = "**汇率变化（7日）**"
REPORT_NO_DATA = "暂无数据"
REPORT_TABLE_HEADER = "| 平台 | 金额 | 笔数 |\n|------|------|------|"

# 按钮回调
ACTION_CANCELLED_TITLE = "操作已取消"
ACTION_CANCELLED_MSG = "已取消该操作"
ACTION_EXPIRED = "操作已过期，请重新发起"
ACTION_FORBIDDEN = "无权执行此操作"
ACTION_TOOL_NOT_FOUND = "工具 {tool_name} 不存在"
ACTION_SUCCESS = "操作成功\n\n{result}"

# feishu_server toast
TOAST_PROCESSING = "处理中"
