"""连连收单结算工具（acquire-* 接口）"""
import json
import uuid
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianSettlementTool(BaseTool):
    name = "lianlian_settlement"
    description = TOOL_DESCRIPTIONS["lianlian_settlement"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_settlement"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create_payment":
                result = client.post("/acquire-request-payment/url", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "business_order_id": kwargs.get("business_order_id", ""),
                    "amount": kwargs.get("amount", "0"),
                    "currency": kwargs.get("currency", "USD"),
                    "payment_method": "Pay with LianLian",
                    "return_url": kwargs.get("return_url", ""),
                })
            elif action == "cancel_payment":
                result = client.post("/acquire-request-payment/cancel", {
                    "request_id": kwargs.get("request_id", ""),
                })
            elif action == "query_payment":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/acquire-request-payment/{req_id}")
            elif action == "create_refund":
                result = client.post("/acquire-payment/refund", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "request_payment_id": kwargs.get("request_payment_id", ""),
                    "send_currency": kwargs.get("send_currency", "USD"),
                    "send_amount": kwargs.get("send_amount", "0"),
                    "reference": kwargs.get("reference", ""),
                })
            elif action == "query_refund":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/acquire-payment/refund/{req_id}")
            elif action == "report":
                result = client.post("/acquire-settlement-report", {
                    "page": kwargs.get("page", 0),
                    "page_size": kwargs.get("page_size", 10),
                })
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
