from source.support.helpers import error_response


class AppException(Exception):
    status_code: int = 500
    code: str = "INTERNAL_ERROR"
    message: str = "An unexpected error occurred"
    details: list[dict] | None = None

    def __init__(self, message: str = None, details: list[dict] = None):
        self.message = message or self.__class__.message
        self.details = details
        super().__init__(self.message)

    def to_response(self) -> dict:
        return error_response(self.code, self.message, self.details)

# --- Custom Exceptions ---

class NotFoundException(AppException):
    status_code = 404
    code = "NOT_FOUND"
    message = "Resource not found"


class ValidationException(AppException):
    status_code = 422
    code = "VALIDATION_ERROR"
    message = "Validation failed"


class UnauthorizedException(AppException):
    status_code = 401
    code = "UNAUTHORIZED"
    message = "Invalid or expired token"


class ForbiddenException(AppException):
    status_code = 403
    code = "FORBIDDEN"
    message = "You don't have permission to access this resource"


class ConflictException(AppException):
    status_code = 409
    code = "CONFLICT"
    message = "Resource already exists"


class BadRequestException(AppException):
    status_code = 400
    code = "BAD_REQUEST"
    message = "Bad request"

