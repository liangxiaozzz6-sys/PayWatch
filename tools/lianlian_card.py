"""连连虚拟信用卡管理工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_UNKNOWN_ACTION, LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianCardTool(BaseTool):
    name = "lianlian_card"
    description = TOOL_DESCRIPTIONS["lianlian_card"]["description"]
    requires_confirmation = True
    parameters = TOOL_DESCRIPTIONS["lianlian_card"]["parameters"]

    def execute(self, action: str, **kwargs) -> str:
        client = get_lianlian_client()
        try:
            if action == "open_service":
                result = client.post("/service/agreement", {
                    "agreed_to_terms_and_conditions": True,
                    "agreement_id": "VCC_AGREEMENT",
                    "payment_method": ["Advertising / Affiliate marketing"],
                })
            elif action == "apply":
                result = client.post("/cards", {
                    "card_name": kwargs.get("card_name", "New Card"),
                    "contact_email": kwargs.get("contact_email", ""),
                    "currency": kwargs.get("currency", "USD"),
                    "per_transaction_limit": kwargs.get("per_transaction_limit", "500.00"),
                    "daily_limit": kwargs.get("daily_limit", "2000.00"),
                    "monthly_limit": kwargs.get("monthly_limit", "10000.00"),
                    "accumulated_spend_limit": kwargs.get("accumulated_spend_limit", "50000.00"),
                })
            elif action == "set_limits":
                result = client.post("/cards/limits", {
                    "card_id": kwargs.get("card_id", ""),
                    "per_transaction_limit": kwargs.get("per_transaction_limit", ""),
                    "daily_limit": kwargs.get("daily_limit", ""),
                    "monthly_limit": kwargs.get("monthly_limit", ""),
                    "accumulated_spend_limit": kwargs.get("accumulated_spend_limit", ""),
                })
            elif action == "cancel":
                result = client.post("/cards/cancel", {"card_id": kwargs.get("card_id", "")})
            elif action == "list":
                result = client.get("/cards/list")
            elif action == "details":
                result = client.get(f"/cards/details/{kwargs.get('card_id', '')}")
            elif action == "sensitive_details":
                result = client.get(f"/cards/sensitive/details/{kwargs.get('card_id', '')}")
            elif action == "sensitive_url":
                result = client.get(f"/cards/sensitive/details/url/{kwargs.get('card_id', '')}")
            elif action == "authorizations":
                result = client.get("/cards/authorizations")
            elif action == "settlements":
                result = client.get("/cards/settlement")
            else:
                return json.dumps({"error": LIANLIAN_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
