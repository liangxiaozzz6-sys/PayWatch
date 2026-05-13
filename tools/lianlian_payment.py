"""连连收单支付 + 退款工具"""
import json
import uuid
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianPaymentTool(BaseTool):
    name = "lianlian_payment"
    description = TOOL_DESCRIPTIONS["lianlian_payment"]["description"]
    requires_confirmation = True
    parameters = TOOL_DESCRIPTIONS["lianlian_payment"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create_url":
                result = client.post("/llg-request-payments/url", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "amount": kwargs.get("amount", "0"),
                    "currency": kwargs.get("currency", "USD"),
                    "purpose": kwargs.get("purpose", ""),
                    "reference": kwargs.get("reference", ""),
                    "return_url": kwargs.get("return_url", ""),
                })
            elif action == "query":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/llg-request-payments/{req_id}")
            elif action == "cancel":
                result = client.post("/llg-request-payments/cancel", {
                    "request_id": kwargs.get("request_id", ""),
                })
            elif action == "create_refund":
                result = client.post("/llg-receipt/refund", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "request_payment_id": kwargs.get("request_payment_id", ""),
                    "send_currency": kwargs.get("send_currency", "USD"),
                    "send_amount": kwargs.get("send_amount", "0"),
                    "reference": kwargs.get("reference", ""),
                })
            elif action == "query_refund":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/llg-receipt/refund/{req_id}")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
