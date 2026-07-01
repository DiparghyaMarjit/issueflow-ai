"""Application exceptions mapped to HTTP responses in middleware."""


class AppException(Exception):
    def __init__(self, message: str, code: str = "app_error") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(
            message=f"{entity} with id '{identifier}' was not found",
            code="not_found",
        )


class ConflictError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="conflict")


class ValidationError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="validation_error")


class AuthenticationError(AppException):
    def __init__(self, message: str = "Invalid credentials") -> None:
        super().__init__(message=message, code="authentication_error")


class AuthorizationError(AppException):
    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message=message, code="authorization_error")


class AIServiceError(AppException):
    def __init__(self, message: str = "AI service unavailable") -> None:
        super().__init__(message=message, code="ai_error")
