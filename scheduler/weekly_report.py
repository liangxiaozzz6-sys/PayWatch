"""周报推送任务"""
import json
import logging
from data.subscription import get_active_subscriptions
from tools.report import ReportTool
from tools.exchange_rate import ExchangeRateTool
from webhook.report_card import build_weekly_report_card
from config import FEISHU_APP_ID, FEISHU_APP_SECRET
from webhook.feishu_client import FeishuClient

logger = logging.getLogger(__name__)

_feishu: FeishuClient | None = None


def _get_feishu() -> FeishuClient:
    global _feishu
    if _feishu is None:
        _feishu = FeishuClient(app_id=FEISHU_APP_ID, app_secret=FEISHU_APP_SECRET)
    return _feishu


async def push_weekly_reports():
    """每周一推送周报给订阅用户"""
    subs = get_active_subscriptions("weekly_report")
    if not subs:
        return

    report_tool = ReportTool()
    rate_tool = ExchangeRateTool()

    report_data = json.loads(report_tool.execute(period="week"))
    rate_data = json.loads(rate_tool.execute())

    card = build_weekly_report_card(report_data, rate_data)

    for sub in subs:
        try:
            _get_feishu().send_card(receive_id=sub["open_id"], card_content=card)
            logger.info("Weekly report sent to %s", sub["open_id"])
        except Exception:
            logger.exception("Failed to send weekly report to %s", sub["open_id"])
