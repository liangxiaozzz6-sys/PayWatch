"""连连联系人管理工具（银行联系人 + 网络联系人）"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianContactsTool(BaseTool):
    name = "lianlian_contacts"
    description = TOOL_DESCRIPTIONS["lianlian_contacts"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_contacts"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create_bank":
                result = client.post("/llg-contacts/bank", {
                    "email": kwargs.get("email", ""),
                    "nickname": kwargs.get("nickname", ""),
                    "merchant_client_id": kwargs.get("merchant_client_id", ""),
                    "bank_account_detail": {
                        "bank_country_code": kwargs.get("bank_country_code", "US"),
                        "account_holder_name": kwargs.get("account_holder_name", ""),
                        "account_currency": kwargs.get("account_currency", "USD"),
                        "account_number": kwargs.get("account_number", ""),
                        "clearing_system": "SWIFT",
                        "swift_code": kwargs.get("swift_code", ""),
                    },
                })
            elif action == "list_bank":
                result = client.get("/llg-contacts/bank/list")
            elif action == "get_bank":
                result = client.get(f"/llg-contacts/bank/{kwargs.get('contact_id', '')}")
            elif action == "delete_bank":
                result = client.delete(f"/llg-contacts/bank/{kwargs.get('contact_id', '')}")
            elif action == "get_bank_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.get(f"/llg-contacts/bank/merchant-client-id/{mid}")
            elif action == "delete_bank_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.delete(f"/llg-contacts/bank/merchant-client-id/{mid}")
            elif action == "sign_agreement":
                result = client.post("/llg-agreements/signing", {
                    "merchant_client_id": kwargs.get("merchant_client_id", ""),
                    "merchant_client_name": kwargs.get("nickname", ""),
                    "country_code": kwargs.get("bank_country_code", "US"),
                    "agreement_type": "ECOMMERCE-SEND-PAYMENT",
                })
            elif action == "list_network":
                result = client.get("/llg-contacts/network/list")
            elif action == "get_network":
                result = client.get(f"/llg-contacts/network/{kwargs.get('contact_id', '')}")
            elif action == "delete_network":
                result = client.delete(f"/llg-contacts/network/{kwargs.get('contact_id', '')}")
            elif action == "get_network_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.get(f"/llg-contacts/network/merchant-client-id/{mid}")
            elif action == "delete_network_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.delete(f"/llg-contacts/network/merchant-client-id/{mid}")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
