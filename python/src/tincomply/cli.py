"""The ``tincomply`` command: run checks from a terminal.

    tincomply tin-match --tin 123456789 --name "Acme Supply LLC"
    tincomply sanctions --name "Acme Supply LLC"
    tincomply status

The API key is read from the TINCOMPLY_API_KEY environment variable.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

from .client import DEFAULT_BASE_URL, SERVICES, TinComply, __version__
from .errors import ApiError, ResultPending, TinComplyError, ValidationError

ADDRESS_FIELDS = ("street", "suite", "city", "state", "zip5", "zip4", "address")


def _add_address(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--street")
    parser.add_argument("--suite")
    parser.add_argument("--city")
    parser.add_argument("--state")
    parser.add_argument("--zip5")
    parser.add_argument("--zip4")
    parser.add_argument("--address", help="the whole address on one line, instead of the parts")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tincomply",
        description="Run TIN Comply checks from the command line. Set TINCOMPLY_API_KEY to your API key.",
    )
    parser.add_argument("--version", action="version", version=f"tincomply {__version__}")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=argparse.SUPPRESS)
    parser.add_argument("--timeout", type=float, default=60.0, help="seconds to wait for each response (default 60)")
    parser.add_argument("--compact", action="store_true", help="print the JSON on one line")
    parser.add_argument(
        "--wait", type=float, default=0.0, metavar="SECONDS",
        help="when a result is not ready, keep checking for up to this many seconds",
    )
    # The same options are accepted after the command too: tincomply status --compact
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--timeout", type=float, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    common.add_argument("--compact", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    common.add_argument("--wait", type=float, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", metavar="command")

    p = commands.add_parser("tin-match", help="IRS TIN and name matching", parents=[common])
    p.add_argument("--tin", required=True)
    p.add_argument("--name", required=True)

    p = commands.add_parser("company-name", help="company name lookup by EIN", parents=[common])
    p.add_argument("--tin", required=True, help="the EIN")

    p = commands.add_parser("ein-lookup", help="EIN lookup by company name", parents=[common])
    p.add_argument("--name", required=True)

    p = commands.add_parser("reveal-ein", help="reveal the EIN of one ein-lookup candidate", parents=[common])
    p.add_argument("--id", required=True, help="the id of the ein-lookup response")
    p.add_argument("--result-id", required=True, help="the candidate's result id")

    p = commands.add_parser("address", help="USPS address validation", parents=[common])
    _add_address(p)

    p = commands.add_parser("company-details", help="company details lookup by name and address", parents=[common])
    p.add_argument("--name")
    _add_address(p)

    p = commands.add_parser("sanctions", help="sanctions and watchlist screening", parents=[common])
    p.add_argument("--name", required=True)

    p = commands.add_parser("giin", help="FATCA GIIN validation", parents=[common])
    p.add_argument("--giin", required=True)

    p = commands.add_parser("lei", help="Legal Entity Identifier validation", parents=[common])
    p.add_argument("--lei", required=True)

    p = commands.add_parser("npi", help="NPI registry lookup", parents=[common])
    p.add_argument("--npi", required=True)
    p.add_argument("--name")

    p = commands.add_parser("medicare", help="Medicare enrollment and opt-out check", parents=[common])
    p.add_argument("--npi", required=True)

    p = commands.add_parser("carrier", help="FMCSA motor carrier verification", parents=[common])
    p.add_argument("--dot", required=True, help="the USDOT number")

    p = commands.add_parser("validate", help="run several services in one check", parents=[common])
    p.add_argument("--services", help="comma-separated service identifiers: " + ", ".join(SERVICES))
    p.add_argument("--tin")
    p.add_argument("--name")
    _add_address(p)
    p.add_argument("--giin")
    p.add_argument("--lei")
    p.add_argument("--npi")
    p.add_argument("--dot")

    p = commands.add_parser("details", help="show a check you already ran", parents=[common])
    p.add_argument("--id", required=True)

    p = commands.add_parser("history", help="list past checks", parents=[common])
    p.add_argument("--page", type=int)
    p.add_argument("--count", type=int)
    p.add_argument("--search")
    p.add_argument("--include-api", action="store_true", default=None)

    p = commands.add_parser("status", help="service status (no API key needed)", parents=[common])
    p.add_argument("--service", choices=SERVICES)
    return parser


def _address(args: argparse.Namespace) -> Dict[str, Any]:
    return {f: getattr(args, f) for f in ADDRESS_FIELDS if getattr(args, f, None) is not None}


def run(args: argparse.Namespace, client: TinComply) -> Dict[str, Any]:
    c = args.command
    if c == "tin-match":
        return client.tin_match(args.tin, args.name)
    if c == "company-name":
        return client.company_name_by_ein(args.tin)
    if c == "ein-lookup":
        return client.ein_by_company_name(args.name)
    if c == "reveal-ein":
        return client.reveal_ein(args.id, args.result_id)
    if c == "address":
        return client.validate_address(**_address(args))
    if c == "company-details":
        return client.company_details(args.name, **_address(args))
    if c == "sanctions":
        return client.screen_sanctions(args.name)
    if c == "giin":
        return client.validate_giin(args.giin)
    if c == "lei":
        return client.validate_lei(args.lei)
    if c == "npi":
        return client.npi_lookup(args.npi, args.name)
    if c == "medicare":
        return client.medicare_enrollment(args.npi)
    if c == "carrier":
        return client.carrier(args.dot)
    if c == "validate":
        services = [s.strip() for s in args.services.split(",") if s.strip()] if args.services else None
        fields = _address(args)
        for name in ("tin", "name", "giin", "lei", "npi", "dot"):
            if getattr(args, name) is not None:
                fields[name] = getattr(args, name)
        return client.validate(services, **fields)
    if c == "details":
        return client.request_details(args.id)
    if c == "history":
        return client.history(page=args.page, count=args.count, search=args.search, include_api=args.include_api)
    if c == "status":
        return client.service_status(args.service) if args.service else client.status()
    raise TinComplyError(f"Unknown command {c!r}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 2
    client = TinComply(base_url=args.base_url, timeout=args.timeout)
    try:
        response = run(args, client)
        if args.wait > 0 and args.command not in ("status", "history", "details", "reveal-ein"):
            response = client.wait_for_result(response, timeout=args.wait)
    except ResultPending as error:
        _print(error.response, args.compact)
        print(f"tincomply: {error}", file=sys.stderr)
        return 3
    except ValidationError as error:
        print(f"tincomply: {error}", file=sys.stderr)
        return 1
    except ApiError as error:
        print(f"tincomply: {error} (HTTP {error.status})", file=sys.stderr)
        return 1
    except TinComplyError as error:
        print(f"tincomply: {error}", file=sys.stderr)
        return 1
    _print(response, args.compact)
    return 0


def _print(value: Any, compact: bool) -> None:
    if value is None:
        return
    text = json.dumps(value, separators=(",", ":")) if compact else json.dumps(value, indent=2)
    print(text)


if __name__ == "__main__":
    raise SystemExit(main())
