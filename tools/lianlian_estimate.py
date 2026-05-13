"""连连费用试算工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianEstimateTool(BaseTool):
    name = "lianlian_estimate"
    description = TOOL_DESCRIPTIONS["lianlian_estimate"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_estimate"]["parameters"]

    def execute(self, action: str = "calculate", **kwargs) -> str:
        client = get_lianlian_client()
        try:
            body = {
                "transaction_type": kwargs.get("transaction_type", "WITHDRAW"),
                "pay_currency": kwargs.get("pay_currency", "USD"),
                "send_currency": kwargs.get("send_currency", "CNY"),
            }
            if kwargs.get("pay_amount"):
                body["pay_amount"] = kwargs["pay_amount"]
            if kwargs.get("send_amount"):
                body["send_amount"] = kwargs["send_amount"]
            result = client.post("/llg-estimate", body)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
