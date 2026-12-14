"""MAGI MCP exceptions."""


class MagiError(Exception):
    """Base MAGI error."""

    def __init__(self, message: str, code: str = "unknown") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class MagiAuthError(MagiError):
    """Authentication failure."""

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message, code="auth_error")


class MagiAPIError(MagiError):
    """Error returned by the MAGI API."""

    def __init__(
        self,
        message: str,
        code: str = "api_error",
        status_code: int | None = None,
    ) -> None:
        self.status_code = status_code
        super().__init__(message, code=code)


class MagiTimeoutError(MagiError):
    """MAGI request timeout."""

    def __init__(self, message: str = "Request timed out") -> None:
        super().__init__(message, code="timeout_error")
