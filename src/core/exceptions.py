"""
Custom exceptions for the CRM application.
"""


class CRMException(Exception):
    """Base exception for CRM application."""

    def __init__(self, message: str = "An error occurred"):
        self.message = message
        super().__init__(self.message)


class UnauthorizedException(CRMException):
    """Raised when user is not authenticated."""
    pass


class ForbiddenException(CRMException):
    """Raised when user doesn't have permission to perform action."""
    pass


class NotFoundException(CRMException):
    """Raised when requested resource is not found."""
    pass


class BusinessRuleException(CRMException):
    """Raised when business rule is violated."""
    pass


class ValidationException(CRMException):
    """Raised when validation fails."""
    pass

