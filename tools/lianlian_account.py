"""连连账户管理工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianAccountTool(BaseTool):
    name = "lianlian_account"
    description = TOOL_DESCRIPTIONS["lianlian_account"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_account"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create":
                result = client.post("/llg-accounts/account", {
                    "email": kwargs.get("email", ""),
                    "country_code": kwargs.get("country_code", "CN"),
                    "entity_type": kwargs.get("entity_type", "CORPORATE"),
                })
            elif action == "get":
                result = client.get("/llg-accounts/account")
            elif action == "create_related":
                result = client.post("/llg-accounts/relate/account", {
                    "account_id": kwargs.get("account_id", ""),
                })
            elif action == "corporate_kyc":
                result = client.post("/llg-accounts/corporate", {
                    "region": kwargs.get("region", "CN"),
                })
            elif action == "individual_kyc":
                result = client.post("/llg-accounts/individual", {
                    "region": kwargs.get("region", "CN"),
                })
            elif action == "authorize":
                result = client.post("/llg-accounts/authorize", {
                    "account_id": kwargs.get("account_id", ""),
                    "client_id": kwargs.get("client_id", ""),
                })
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
