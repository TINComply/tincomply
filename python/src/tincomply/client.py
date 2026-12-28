"""The TIN Comply API client.

Uses only the Python standard library. Every method returns the API's JSON response as a
plain ``dict`` (see https://www.tincomply.com/help-center/api for the fields of each one).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

from .errors import (
    ApiError,
    AuthenticationError,
    ConnectionFailed,
    NotFoundError,
    ResultPending,
    TinComplyError,
    ValidationError,
)

__version__ = "0.1.0"

DEFAULT_BASE_URL = "https://www.tincomply.com/api/v1"

#: The service identifiers accepted in ``requestedServices`` and in ``/status/{service}``.
SERVICES = (
    "irs-tin-name-matching",
    "company-name-lookup-by-ein",
    "company-ein-lookup-by-name",
    "address-validation",
    "company-details-lookup-by-name-address",
    "list-sanctions",
    "fatca-giin",
    "legal-entity-identifier",
    "npi-registry",
    "medicare-enrollment",
    "fmcsa-carrier",
)

#: The key each service's result is returned under in a validation response.
RESULT_KEYS = {
    "irs-tin-name-matching": "irsTinNameMatchingResult",
    "company-name-lookup-by-ein": "companyNameLookupByEinResult",
    "company-ein-lookup-by-name": "companyEinLookupByNameResult",
    "address-validation": "addressValidationResult",
    "company-details-lookup-by-name-address": "companyDetailsLookupByNameAddressResult",
    "list-sanctions": "listSanctionsMatchResult",
    "fatca-giin": "fatcaGiinResult",
    "legal-entity-identifier": "legalEntityIdentifierResult",
    "npi-registry": "npiRegistryResult",
    "medicare-enrollment": "medicareEnrollmentResult",
    "fmcsa-carrier": "fmcsaCarrierResult",
}

#: What the ``result`` code of an IRS TIN match means.
IRS_RESULT_CODES = {
    0: "TIN and Name match",
    1: "TIN was missing or not 9-digit numeric",
    2: "TIN entered is not currently issued",
    3: "TIN and Name combination does not match IRS records",
    4: "Invalid TIN Matching request",
    5: "Duplicate TIN Matching request",
    6: "TIN and Name combination matches IRS SSN records",
    7: "TIN and Name combination matches IRS EIN records",
    8: "TIN and Name combination matches IRS SSN and EIN records",
}

Json = Dict[str, Any]


def pending_services(response: Json) -> List[str]:
    """The services in a validation response whose result is not final yet.

    A result with ``completed: false`` means its upstream source (the IRS, for example) was
    unavailable. TIN Comply retries it; call :meth:`TinComply.request_details` with the
    response's ``id`` later, or use :meth:`TinComply.wait_for_result`.
    """
    waiting = []
    for service, key in RESULT_KEYS.items():
        result = response.get(key)
        if isinstance(result, dict) and result.get("completed") is False:
            waiting.append(service)
    return waiting


def is_complete(response: Json) -> bool:
    """True when every result in a validation response is final."""
    return not pending_services(response)


def irs_match(response: Json) -> Optional[bool]:
    """Whether an IRS TIN match came back as a match.

    Returns ``True`` for result codes 0, 6, 7 and 8, ``False`` for any other code, and
    ``None`` when the response has no final IRS result yet.
    """
    result = response.get("irsTinNameMatchingResult")
    if not isinstance(result, dict) or result.get("completed") is False or result.get("result") is None:
        return None
    return result["result"] in (0, 6, 7, 8)


def _clean(fields: Dict[str, Any]) -> Json:
    return {k: v for k, v in fields.items() if v is not None}


class TinComply:
    """A client for the TIN Comply API.

    Args:
        api_key: your API key. When omitted, the ``TINCOMPLY_API_KEY`` environment variable
            is used. Create keys in the portal under Admin > API Key Management.
        base_url: the API root. Change it only for testing.
        timeout: seconds to wait for each response.

    Example::

        from tincomply import TinComply

        client = TinComply()  # reads TINCOMPLY_API_KEY
        response = client.tin_match("123456789", "Acme Supply LLC")
        print(response["irsTinNameMatchingResult"]["message"])
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("TINCOMPLY_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def __repr__(self) -> str:  # never show the key
        return f"TinComply(base_url={self.base_url!r})"

    # ------------------------------------------------------------------ validations

    def tin_match(self, tin: str, name: str) -> Json:
        """IRS TIN and name matching. One check.

        Read ``response["irsTinNameMatchingResult"]``: ``result`` is the IRS code (see
        :data:`IRS_RESULT_CODES`), ``message`` explains it, and ``completed`` is ``False``
        when the IRS was unavailable and the answer is still to come.
        """
        return self._validate_one("irs-tin-name-matching", {"tin": tin, "name": name})

    def company_name_by_ein(self, tin: str) -> Json:
        """Looks up the company name registered to an EIN."""
        return self._validate_one("company-name-lookup-by-ein", {"tin": tin})

    def ein_by_company_name(self, name: str) -> Json:
        """Finds candidate companies, with masked EINs, for a company name.

        Each candidate carries a result id; pass it to :meth:`reveal_ein` to unmask the one
        you choose (one reveal per lookup is included at no extra check).
        """
        return self._validate_one("company-ein-lookup-by-name", {"name": name})

    def reveal_ein(self, id: str, result_id: str) -> Json:
        """Reveals the full EIN of one candidate from :meth:`ein_by_company_name`."""
        return self._post("/request-details/reveal-ein", {"id": id, "resultId": result_id})

    def validate_address(
        self,
        street: Optional[str] = None,
        *,
        suite: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip5: Optional[str] = None,
        zip4: Optional[str] = None,
        address: Optional[str] = None,
    ) -> Json:
        """USPS address validation and standardization.

        Send the parts (``street``, ``city``, ``state``, ``zip5``) or the whole address on
        one line as ``address``.
        """
        return self._validate_one(
            "address-validation",
            {"street": street, "suite": suite, "city": city, "state": state, "zip5": zip5, "zip4": zip4, "address": address},
        )

    def company_details(
        self,
        name: Optional[str] = None,
        *,
        street: Optional[str] = None,
        suite: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip5: Optional[str] = None,
        zip4: Optional[str] = None,
        address: Optional[str] = None,
    ) -> Json:
        """Looks up company details by name, address or both."""
        return self._validate_one(
            "company-details-lookup-by-name-address",
            {"name": name, "street": street, "suite": suite, "city": city, "state": state, "zip5": zip5, "zip4": zip4, "address": address},
        )

    def screen_sanctions(self, name: str) -> Json:
        """Screens a name against sanctions and watchlists (OFAC SDN and 330+ others)."""
        return self._validate_one("list-sanctions", {"name": name})

    def validate_giin(self, giin: str) -> Json:
        """Validates a FATCA GIIN against the IRS FFI list."""
        return self._validate_one("fatca-giin", {"giin": giin})

    def validate_lei(self, lei: str) -> Json:
        """Validates a Legal Entity Identifier."""
        return self._validate_one("legal-entity-identifier", {"lei": lei})

    def npi_lookup(self, npi: str, name: Optional[str] = None) -> Json:
        """Looks up a provider in the NPI registry. Send ``name`` to have it compared."""
        return self._validate_one("npi-registry", {"npi": npi, "name": name})

    def medicare_enrollment(self, npi: str) -> Json:
        """Checks a provider's Medicare enrollment and opt-out status."""
        return self._validate_one("medicare-enrollment", {"npi": npi})

    def carrier(self, dot: str) -> Json:
        """Verifies a motor carrier with the FMCSA by USDOT number."""
        return self._validate_one("fmcsa-carrier", {"dot": str(dot)})

    def validate(self, services: Optional[Sequence[str]] = None, **fields: Any) -> Json:
        """Runs several services in one call, for one check.

        Args:
            services: the service identifiers to run (see :data:`SERVICES`). When omitted,
                the API runs every service your account has enabled that the fields support.
            **fields: ``tin``, ``name``, ``street``, ``suite``, ``city``, ``state``,
                ``zip5``, ``zip4``, ``address``, ``giin``, ``lei``, ``npi``, ``dot``.

        Example::

            client.validate(
                ["irs-tin-name-matching", "list-sanctions"],
                tin="123456789", name="Acme Supply LLC",
            )
        """
        body = _clean(fields)
        if services is not None:
            body["requestedServices"] = list(services)
        return self._post("/validate", body)

    # ------------------------------------------------------------------ results

    def request_details(self, id: str) -> Json:
        """Returns a check you already ran, with its full results. Uses no check.

        Needs a key with the History permission.
        """
        return self._post("/request-details", {"id": id})

    def history(
        self,
        *,
        page: Optional[int] = None,
        count: Optional[int] = None,
        search: Optional[str] = None,
        include_api: Optional[bool] = None,
    ) -> Json:
        """Lists past checks, newest first. Needs a key with the History permission.

        Args:
            page: page number, starting at 1.
            count: page size.
            search: a name or the last four digits of a TIN.
            include_api: include checks made with API keys, not only portal checks.
        """
        return self._post("/history", _clean({"page": page, "count": count, "search": search, "includeApi": include_api}))

    def wait_for_result(self, response_or_id: Union[Json, str], *, timeout: float = 300.0, interval: float = 5.0) -> Json:
        """Polls :meth:`request_details` until every result is final.

        Pass a validation response or its ``id``. A response that is already complete is
        returned as it is, without a call.

        Raises:
            ResultPending: ``timeout`` seconds passed and a service was still working.
        """
        if isinstance(response_or_id, dict):
            if is_complete(response_or_id):
                return response_or_id
            request_id = response_or_id.get("id")
            if not request_id:
                raise TinComplyError("The response has no id to look up.")
        else:
            request_id = response_or_id
        deadline = time.monotonic() + timeout
        last: Optional[Json] = None
        while True:
            last = self.request_details(request_id)
            waiting = pending_services(last)
            if not waiting:
                return last
            if time.monotonic() + interval > deadline:
                raise ResultPending(
                    f"Still waiting on {', '.join(waiting)} after {timeout:g} seconds.", last, waiting
                )
            time.sleep(interval)

    # ------------------------------------------------------------------ status

    def status(self) -> Json:
        """The operating status of every validation service. No API key needed.

        Codes: 0 operational, 1 degraded, 2 partial outage, 3 major outage.
        """
        return self._request("GET", "/status", auth=False)

    def service_status(self, service: str) -> Json:
        """The operating status of one service (see :data:`SERVICES`). No API key needed."""
        if service not in SERVICES:
            raise ValueError(f"Unknown service {service!r}. Expected one of: {', '.join(SERVICES)}")
        return self._request("GET", "/status/" + urllib.parse.quote(service, safe=""), auth=False)

    # ------------------------------------------------------------------ plumbing

    def _validate_one(self, service: str, fields: Dict[str, Any]) -> Json:
        return self._post("/validate/" + service, _clean(fields))

    def _post(self, path: str, body: Json) -> Json:
        return self._request("POST", path, body)

    def _request(self, method: str, path: str, body: Optional[Json] = None, *, auth: bool = True) -> Json:
        headers = {"Accept": "application/json", "User-Agent": f"tincomply-python/{__version__}"}
        if auth:
            if not self.api_key:
                raise AuthenticationError(
                    "No API key. Pass api_key or set the TINCOMPLY_API_KEY environment variable.", 401
                )
            headers["X-API-Key"] = self.api_key
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(self.base_url + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                status, text = response.status, response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            status, text = error.code, error.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            reason = getattr(error, "reason", error)
            raise ConnectionFailed(f"Could not reach {self.base_url}: {reason}") from error

        parsed: Any = None
        if text.strip():
            try:
                parsed = json.loads(text)
            except ValueError:
                parsed = None
        if 200 <= status < 300:
            if isinstance(parsed, dict):
                return parsed
            if parsed is None:
                raise ApiError(f"The API answered {status} without a JSON body.", status, text)
            return {"results": parsed}
        raise _error_for(status, parsed if parsed is not None else text)


def _error_for(status: int, body: Any) -> ApiError:
    message = _message(status, body)
    if status == 400:
        return ValidationError(message, status, body)
    if status == 401:
        return AuthenticationError(message, status, body)
    if status == 404:
        return NotFoundError(message, status, body)
    return ApiError(message, status, body)


def _message(status: int, body: Any) -> str:
    if isinstance(body, dict):
        if isinstance(body.get("message"), str):
            return body["message"]
        if isinstance(body.get("errors"), list) and body["errors"]:
            return "; ".join(str(e) for e in body["errors"])
        problems: List[str] = []
        for field, items in body.items():
            for item in items if isinstance(items, list) else [items]:
                problems.append(str(item) if field in ("*", "Request") else f"{field}: {item}")
        if problems:
            return "; ".join(problems)
    return f"The API answered HTTP {status}."


__all__: Iterable[str] = (
    "TinComply",
    "SERVICES",
    "RESULT_KEYS",
    "IRS_RESULT_CODES",
    "DEFAULT_BASE_URL",
    "pending_services",
    "is_complete",
    "irs_match",
)
