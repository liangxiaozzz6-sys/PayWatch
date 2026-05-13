"""连连提现工具"""
import json
import uuid
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianWithdrawTool(BaseTool):
    name = "lianlian_withdraw"
    description = TOOL_DESCRIPTIONS["lianlian_withdraw"]["description"]
    requires_confirmation = True
    parameters = TOOL_DESCRIPTIONS["lianlian_withdraw"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create":
                result = client.post("/llg-withdraw", {
                    "request_id": kwargs.get("request_id", str(uuid.uuid4())),
                    "beneficiary_id": kwargs.get("beneficiary_id", ""),
                    "withdraw_currency": kwargs.get("withdraw_currency", "USD"),
                    "withdraw_amount": kwargs.get("withdraw_amount", "0"),
                    "reference": kwargs.get("reference", ""),
                })
            elif action == "query":
                req_id = kwargs.get("request_id", "")
                result = client.get(f"/llg-withdraw/{req_id}")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
