"""Errors raised by the TIN Comply client."""
from __future__ import annotations

from typing import Any, Dict, List, Optional


class TinComplyError(Exception):
    """Base class for every error this library raises."""


class ApiError(TinComplyError):
    """The API answered with an error status.

    Attributes:
        status: the HTTP status code.
        body: the parsed JSON body, or the raw text when it was not JSON.
    """

    def __init__(self, message: str, status: int, body: Any = None) -> None:
        super().__init__(message)
        self.status = status
        self.body = body


class AuthenticationError(ApiError):
    """401: the API key is missing, not recognized, or lacks the permission the endpoint needs."""


class ValidationError(ApiError):
    """400: the request could not be processed.

    ``errors`` maps each field at fault to the list of problems found with it.
    """

    def __init__(self, message: str, status: int, body: Any = None) -> None:
        super().__init__(message, status, body)
        self.errors: Dict[str, List[str]] = {}
        if isinstance(body, dict):
            for field, problems in body.items():
                if isinstance(problems, list):
                    self.errors[str(field)] = [str(p) for p in problems]
                elif problems is not None:
                    self.errors[str(field)] = [str(problems)]


class NotFoundError(ApiError):
    """404: the request id was not found on your account."""


class ConnectionFailed(TinComplyError):
    """The API could not be reached (DNS, TLS, timeout, connection refused)."""


class ResultPending(TinComplyError):
    """``wait_for_result`` gave up before every service had a final answer.

    ``response`` is the last response seen; ``pending`` lists the services still working.
    """

    def __init__(self, message: str, response: Optional[Dict[str, Any]], pending: List[str]) -> None:
        super().__init__(message)
        self.response = response
        self.pending = pending
