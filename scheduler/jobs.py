"""定时检查任务"""
import logging
from data.subscription import get_active_subscriptions
from data.rate_provider import RateProvider
from webhook.notification_card import build_rate_alert_card
from config import FEISHU_APP_ID, FEISHU_APP_SECRET
from webhook.feishu_client import FeishuClient

logger = logging.getLogger(__name__)

_feishu: FeishuClient | None = None


def _get_feishu() -> FeishuClient:
    global _feishu
    if _feishu is None:
        _feishu = FeishuClient(app_id=FEISHU_APP_ID, app_secret=FEISHU_APP_SECRET)
    return _feishu


async def check_rate_alerts():
    """检查汇率提醒：当前汇率触达用户设定阈值时推送通知"""
    subs = get_active_subscriptions("rate_alert")
    if not subs:
        return

    provider = RateProvider()
    rate_cache = {}

    for sub in subs:
        try:
            config = sub["config"]
            pair = config.get("pair", "USD/CNY")
            threshold = float(config.get("threshold", 0))
            direction = config.get("direction", ">=")

            if pair not in rate_cache:
                rate_cache[pair] = provider.get_rate(pair)

            current_rate = rate_cache[pair]
            if current_rate is None:
                continue

            triggered = False
            if direction == ">=" and current_rate >= threshold:
                triggered = True
            elif direction == "<=" and current_rate <= threshold:
                triggered = True

            if triggered:
                card = build_rate_alert_card(pair, current_rate, threshold, direction)
                _get_feishu().send_card(receive_id=sub["open_id"], card_content=card)
                logger.info("Rate alert triggered for %s: %s %s %s (current: %s)",
                            sub["open_id"], pair, direction, threshold, current_rate)
        except Exception:
            logger.exception("Error checking rate alert for %s", sub.get("open_id"))
