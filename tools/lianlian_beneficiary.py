"""连连收款人/受益人管理工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianBeneficiaryTool(BaseTool):
    name = "lianlian_beneficiary"
    description = TOOL_DESCRIPTIONS["lianlian_beneficiary"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_beneficiary"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "connect":
                result = client.post("/llg-beneficiary/connect", {
                    "merchant_client_id": kwargs.get("merchant_client_id", ""),
                    "merchant_client_name": kwargs.get("merchant_client_name", ""),
                    "country_code": kwargs.get("country_code", "US"),
                    "agreement_type": "ECOMMERCE-SEND-PAYMENT",
                })
            elif action == "create":
                result = client.post("/llg-beneficiary", {
                    "beneficiary_type": kwargs.get("beneficiary_type", "BANK_ACCOUNT"),
                    "merchant_client_id": kwargs.get("merchant_client_id", ""),
                    "entity_type": kwargs.get("entity_type", "CORPORATE"),
                })
            elif action == "get":
                result = client.get(f"/llg-beneficiary/{kwargs.get('beneficiary_id', '')}")
            elif action == "delete":
                result = client.delete(f"/llg-beneficiary/{kwargs.get('beneficiary_id', '')}")
            elif action == "list":
                result = client.post("/llg-beneficiary/list", {
                    "beneficiary_type": kwargs.get("beneficiary_type", "BANK_ACCOUNT"),
                    "page": 0,
                    "page_size": 20,
                })
            elif action == "get_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.get(f"/llg-beneficiary/merchant-client-id/{mid}")
            elif action == "delete_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.delete(f"/llg-beneficiary/merchant-client-id/{mid}")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
