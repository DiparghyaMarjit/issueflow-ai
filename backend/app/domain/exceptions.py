"""Domain-level exceptions mapped to HTTP responses at the API boundary."""


class DomainError(Exception):
    """Base class for all domain errors."""

    def __init__(self, message: str, code: str = "domain_error") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class EntityNotFoundError(DomainError):
    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(
            message=f"{entity} with id '{identifier}' was not found",
            code="not_found",
        )


class DuplicateEntityError(DomainError):
    def __init__(self, entity: str, field: str) -> None:
        super().__init__(
            message=f"{entity} with this {field} already exists",
            code="duplicate",
        )


class ValidationError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="validation_error")


class AuthenticationError(DomainError):
    def __init__(self, message: str = "Invalid credentials") -> None:
        super().__init__(message=message, code="authentication_error")


class AuthorizationError(DomainError):
    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message=message, code="authorization_error")
