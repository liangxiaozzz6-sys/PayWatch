from abc import ABC, abstractmethod
from typing import Any

_tool_registry: dict[str, "BaseTool"] = {}


class BaseTool(ABC):
    name: str = ""
    description: str = ""
    parameters: dict = {}
    requires_confirmation: bool = False

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.name:
            _tool_registry[cls.name] = cls()

    @abstractmethod
    def execute(self, **kwargs) -> str:
        ...

    def to_function_schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


def get_all_tools() -> list["BaseTool"]:
    return list(_tool_registry.values())


def get_tool(name: str) -> "BaseTool | None":
    return _tool_registry.get(name)
