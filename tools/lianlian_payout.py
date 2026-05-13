"""连连付款操作工具（付款 + 锁汇）"""
import json
import uuid
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianPayoutTool(BaseTool):
    name = "lianlian_payout"
    description = TOOL_DESCRIPTIONS["lianlian_payout"]["description"]
    requires_confirmation = True
    parameters = TOOL_DESCRIPTIONS["lianlian_payout"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create":
                result = client.post("/llg-payouts", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "payee_id": kwargs.get("payee_id", ""),
                    "source_currency": kwargs.get("source_currency", "USD"),
                    "source_amount": kwargs.get("source_amount", "0"),
                    "target_currency": kwargs.get("target_currency", "USD"),
                    "target_amount": kwargs.get("target_amount", "0"),
                    "reference": kwargs.get("reference", ""),
                })
            elif action == "query":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/llg-payouts/{req_id}")
            elif action == "lock_fx":
                result = client.post("/llg-conversions/lockfx", {
                    "sell_currency": kwargs.get("sell_currency", "USD"),
                    "buy_currency": kwargs.get("buy_currency", "CNY"),
                    "validity": "T_0",
                })
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
