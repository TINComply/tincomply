"""Official Python client for the TIN Comply API.

    from tincomply import TinComply

    client = TinComply()  # reads TINCOMPLY_API_KEY
    response = client.tin_match("123456789", "Acme Supply LLC")

Documentation: https://www.tincomply.com/help-center/api
"""
from .client import (
    DEFAULT_BASE_URL,
    IRS_RESULT_CODES,
    RESULT_KEYS,
    SERVICES,
    TinComply,
    __version__,
    irs_match,
    is_complete,
    pending_services,
)
from .errors import (
    ApiError,
    AuthenticationError,
    ConnectionFailed,
    NotFoundError,
    ResultPending,
    TinComplyError,
    ValidationError,
)

__all__ = [
    "TinComply",
    "SERVICES",
    "RESULT_KEYS",
    "IRS_RESULT_CODES",
    "DEFAULT_BASE_URL",
    "pending_services",
    "is_complete",
    "irs_match",
    "TinComplyError",
    "ApiError",
    "AuthenticationError",
    "ValidationError",
    "NotFoundError",
    "ConnectionFailed",
    "ResultPending",
    "__version__",
]
