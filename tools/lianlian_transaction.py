"""连连交易查询工具"""
import json
from tools.base import BaseTool
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError, LianLianAPIError
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import LIANLIAN_API_ERROR, LIANLIAN_SERVICE_ERROR


class LianLianTransactionTool(BaseTool):
    name = "lianlian_transaction"
    description = TOOL_DESCRIPTIONS["lianlian_transaction"]["description"]
    parameters = TOOL_DESCRIPTIONS["lianlian_transaction"]["parameters"]

    def execute(self, action: str = "query", **kwargs) -> str:
        client = get_lianlian_client()
        try:
            params = {}
            if kwargs.get("type"):
                params["type"] = kwargs["type"]
            if kwargs.get("status"):
                params["status"] = kwargs["status"]
            if kwargs.get("currency"):
                params["currency"] = kwargs["currency"]
            params["page"] = kwargs.get("page", 0)
            params["page_size"] = kwargs.get("page_size", 20)

            result = client.get("/llg-transactions", params)
            return json.dumps(result, ensure_ascii=False)
        except LianLianAPIError as e:
            return json.dumps({"error": LIANLIAN_API_ERROR.format(message=e.message), "code": e.code}, ensure_ascii=False)
        except LianLianError as e:
            return json.dumps({"error": LIANLIAN_SERVICE_ERROR.format(error=str(e))}, ensure_ascii=False)
