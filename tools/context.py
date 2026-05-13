"""工具执行上下文：通过 contextvars 传递 open_id 等请求级信息"""
from contextvars import ContextVar

_current_open_id: ContextVar[str] = ContextVar("current_open_id", default="__global__")


def set_open_id(open_id: str):
    _current_open_id.set(open_id)


def get_open_id() -> str:
    return _current_open_id.get()
