"""连连收款账户（VBA）管理工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianReceivingTool(BaseTool):
    name = "lianlian_receiving"
    description = TOOL_DESCRIPTIONS["lianlian_receiving"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_receiving"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create_account":
                result = client.post("/llg-receiving/accounts", {
                    "country_code": kwargs.get("country_code", "US"),
                    "currency": kwargs.get("currency", "USD"),
                    "receive_category": ["ECOMMERCE"],
                    "nick_name": kwargs.get("nick_name", ""),
                })
            elif action == "list_accounts":
                result = client.get("/llg-receiving/accounts")
            elif action == "get_account":
                aid = kwargs.get("account_id", "")
                result = client.get(f"/llg-receiving/accounts/{aid}")
            elif action == "confirm_deposit":
                result = client.post("/llg-receivings/deposit", {
                    "request_id": kwargs.get("request_id", ""),
                    "id": kwargs.get("deposit_id", ""),
                    "business_type": "ECOMMERCE",
                    "action_type": kwargs.get("action_type", "PROCESS"),
                })
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
