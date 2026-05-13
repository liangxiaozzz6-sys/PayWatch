"""连连付款人管理工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianPayerTool(BaseTool):
    name = "lianlian_payer"
    description = TOOL_DESCRIPTIONS["lianlian_payer"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_payer"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "create":
                result = client.post("/llg-contacts/payer", {
                    "merchant_client_id": kwargs.get("merchant_client_id", ""),
                    "payer_type": kwargs.get("payer_type", "CORPORATE"),
                    "payer_name": kwargs.get("payer_name", ""),
                    "country_code": kwargs.get("country_code", "US"),
                })
            elif action == "get":
                result = client.get(f"/llg-contacts/payer/{kwargs.get('payer_id', '')}")
            elif action == "delete":
                result = client.delete(f"/llg-contacts/payer/{kwargs.get('payer_id', '')}")
            elif action == "get_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.get(f"/llg-contacts/payer/merchant-client-id/{mid}")
            elif action == "delete_by_mid":
                mid = kwargs.get("merchant_client_id", "")
                result = client.delete(f"/llg-contacts/payer/merchant-client-id/{mid}")
            elif action == "list":
                result = client.get("/llg-contacts/payer/list")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
