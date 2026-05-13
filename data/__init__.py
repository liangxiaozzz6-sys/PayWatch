from data.provider import DataProvider
from config import DATA_PROVIDER

_instance: DataProvider | None = None


def get_provider() -> DataProvider:
    """获取数据提供者单例，通过 config.DATA_PROVIDER 切换"""
    global _instance
    if _instance is None:
        if DATA_PROVIDER == "mysql":
            from data.mysql_provider import MySQLProvider
            _instance = MySQLProvider()
        elif DATA_PROVIDER == "lianlian":
            from data.lianlian_provider import LianLianProvider
            _instance = LianLianProvider()
        else:
            from data.mock_provider import MockProvider
            _instance = MockProvider()
    return _instance
