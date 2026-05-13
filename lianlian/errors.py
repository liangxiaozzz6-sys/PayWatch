"""连连支付异常类"""


class LianLianError(Exception):
    pass


class LianLianAPIError(LianLianError):
    def __init__(self, code: str, message: str, trace_id: str = ""):
        self.code = code
        self.message = message
        self.trace_id = trace_id
        super().__init__(f"[{code}] {message}")


class LianLianSignatureError(LianLianError):
    pass


class LianLianTimeoutError(LianLianError):
    pass


class LianLianRetryExhaustedError(LianLianError):
    pass
