"""Unit tests. They run against a small local HTTP server, never the real API."""
import io
import json
import os
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer

from tincomply import (
    ApiError,
    AuthenticationError,
    ConnectionFailed,
    NotFoundError,
    ResultPending,
    TinComply,
    ValidationError,
    irs_match,
    is_complete,
    pending_services,
)
from tincomply.cli import main as cli

KEY = "test-key"


class Handler(BaseHTTPRequestHandler):
    calls = []          # (method, path, headers, body)
    details_calls = 0

    def log_message(self, *args):
        pass

    def _send(self, status, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        Handler.calls.append(("GET", self.path, {k.lower(): v for k, v in self.headers.items()}, None))
        if self.path == "/status":
            return self._send(200, {"list-sanctions": {"code": 0, "message": "Operational"}})
        if self.path == "/status/list-sanctions":
            return self._send(200, {"list-sanctions": {"code": 0, "message": "Operational"}, "lastUpdated": "2026-12-28T02:19:00Z"})
        self._send(405, b"<html>nope</html>", "text/html")

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        Handler.calls.append(("POST", self.path, {k.lower(): v for k, v in self.headers.items()}, body))
        if self.headers.get("X-API-Key") != KEY:
            return self._send(401, {"message": "Invalid API Key"})
        if self.path == "/validate/list-sanctions":
            if "name" not in body:
                return self._send(400, {"*": ["At least one field is required."], "Request": ["Name missing for the requested List service"]})
            return self._send(200, {"id": "abc", "request": body, "listSanctionsMatchResult": {"completed": True, "anyFiltered": False}})
        if self.path == "/validate/irs-tin-name-matching":
            if body.get("name") == "PENDING CO":
                return self._send(200, {"id": "pend", "irsTinNameMatchingResult": {"completed": False}})
            return self._send(200, {"id": "irs1", "irsTinNameMatchingResult": {"result": 7, "message": "TIN and Name combination matches IRS EIN records", "completed": True}})
        if self.path == "/request-details":
            if body.get("id") == "pend":
                Handler.details_calls += 1
                done = Handler.details_calls >= 2
                result = {"result": 3, "message": "TIN and Name combination does not match IRS records", "completed": True} if done else {"completed": False}
                return self._send(200, {"id": "pend", "irsTinNameMatchingResult": result})
            if body.get("id") == "never":
                return self._send(200, {"id": "never", "irsTinNameMatchingResult": {"completed": False}})
            if body.get("id") == "abc":
                return self._send(200, {"id": "abc", "listSanctionsMatchResult": {"completed": True, "total": 0, "results": []}})
            return self._send(404, {"url": "/api/v1/request-details", "errors": ["The id provided could not be found"]})
        if self.path == "/validate":
            return self._send(200, {"id": "multi", "request": body})
        if self.path == "/history":
            return self._send(200, {"results": {"page": body.get("page", 1), "items": []}})
        if self.path == "/request-details/reveal-ein":
            return self._send(200, {"ein": "12-3456789"})
        if self.path.startswith("/validate/"):
            return self._send(200, {"id": "x", "request": body, "path": self.path})
        self._send(500, b"boom", "text/plain")


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Handler.calls.clear()
        Handler.details_calls = 0
        self.client = TinComply(KEY, base_url=self.url + "/", timeout=5)

    def last(self):
        return Handler.calls[-1]

    def test_sends_key_json_and_user_agent(self):
        self.client.screen_sanctions("ACME SUPPLY LLC")
        method, path, headers, body = self.last()
        self.assertEqual((method, path), ("POST", "/validate/list-sanctions"))
        self.assertEqual(headers["x-api-key"], KEY)
        self.assertEqual(headers["content-type"], "application/json")
        self.assertTrue(headers["user-agent"].startswith("tincomply-python/"))
        self.assertEqual(body, {"name": "ACME SUPPLY LLC"})

    def test_every_service_goes_to_its_endpoint(self):
        c = self.client
        cases = [
            (lambda: c.tin_match("123456789", "ACME"), "/validate/irs-tin-name-matching", {"tin": "123456789", "name": "ACME"}),
            (lambda: c.company_name_by_ein("123456789"), "/validate/company-name-lookup-by-ein", {"tin": "123456789"}),
            (lambda: c.ein_by_company_name("ACME"), "/validate/company-ein-lookup-by-name", {"name": "ACME"}),
            (lambda: c.validate_address("1 Main St", city="Austin", state="TX", zip5="78701"), "/validate/address-validation",
             {"street": "1 Main St", "city": "Austin", "state": "TX", "zip5": "78701"}),
            (lambda: c.validate_address(address="1 Main St, Austin TX 78701"), "/validate/address-validation", {"address": "1 Main St, Austin TX 78701"}),
            (lambda: c.company_details("ACME", city="Austin"), "/validate/company-details-lookup-by-name-address", {"name": "ACME", "city": "Austin"}),
            (lambda: c.validate_giin("98Q96B.00000.LE.250"), "/validate/fatca-giin", {"giin": "98Q96B.00000.LE.250"}),
            (lambda: c.validate_lei("5493001KJTIIGC8Y1R12"), "/validate/legal-entity-identifier", {"lei": "5493001KJTIIGC8Y1R12"}),
            (lambda: c.npi_lookup("1234567893"), "/validate/npi-registry", {"npi": "1234567893"}),
            (lambda: c.npi_lookup("1234567893", "DR A"), "/validate/npi-registry", {"npi": "1234567893", "name": "DR A"}),
            (lambda: c.medicare_enrollment("1234567893"), "/validate/medicare-enrollment", {"npi": "1234567893"}),
            (lambda: c.carrier(123456), "/validate/fmcsa-carrier", {"dot": "123456"}),
            (lambda: c.reveal_ein("abc", "r1"), "/request-details/reveal-ein", {"id": "abc", "resultId": "r1"}),
            (lambda: c.request_details("abc"), "/request-details", {"id": "abc"}),
            (lambda: c.history(page=2, count=10, search="acme", include_api=True), "/history",
             {"page": 2, "count": 10, "search": "acme", "includeApi": True}),
            (lambda: c.history(), "/history", {}),
        ]
        for call, path, body in cases:
            call()
            self.assertEqual((self.last()[1], self.last()[3]), (path, body))

    def test_validate_sends_requested_services(self):
        self.client.validate(["irs-tin-name-matching", "list-sanctions"], tin="123456789", name="ACME", city=None)
        self.assertEqual(self.last()[3], {"tin": "123456789", "name": "ACME", "requestedServices": ["irs-tin-name-matching", "list-sanctions"]})
        self.client.validate(name="ACME")
        self.assertEqual(self.last()[3], {"name": "ACME"})

    def test_status_needs_no_key(self):
        client = TinComply(None, base_url=self.url)
        client.api_key = None
        self.assertIn("list-sanctions", client.status())
        self.assertNotIn("x-api-key", self.last()[2])
        self.assertIn("lastUpdated", client.service_status("list-sanctions"))
        with self.assertRaises(ValueError):
            client.service_status("nope")

    def test_missing_key_is_refused_before_any_call(self):
        client = TinComply(None, base_url=self.url)
        client.api_key = None
        with self.assertRaises(AuthenticationError):
            client.screen_sanctions("ACME")
        self.assertEqual(Handler.calls, [])

    def test_key_from_environment(self):
        old = os.environ.get("TINCOMPLY_API_KEY")
        os.environ["TINCOMPLY_API_KEY"] = KEY
        try:
            self.assertEqual(TinComply(base_url=self.url).screen_sanctions("ACME")["id"], "abc")
        finally:
            if old is None:
                del os.environ["TINCOMPLY_API_KEY"]
            else:
                os.environ["TINCOMPLY_API_KEY"] = old

    def test_repr_hides_the_key(self):
        self.assertNotIn(KEY, repr(self.client))

    def test_errors(self):
        with self.assertRaises(AuthenticationError) as e:
            TinComply("wrong", base_url=self.url).screen_sanctions("ACME")
        self.assertEqual((e.exception.status, str(e.exception)), (401, "Invalid API Key"))

        with self.assertRaises(ValidationError) as e:
            self.client._post("/validate/list-sanctions", {})
        self.assertEqual(e.exception.status, 400)
        self.assertEqual(e.exception.errors["Request"], ["Name missing for the requested List service"])
        self.assertIn("Name missing", str(e.exception))

        with self.assertRaises(NotFoundError) as e:
            self.client.request_details("missing")
        self.assertEqual(str(e.exception), "The id provided could not be found")

        with self.assertRaises(ApiError) as e:
            self.client._post("/boom", {})
        self.assertEqual((e.exception.status, e.exception.body), (500, "boom"))

        with self.assertRaises(ApiError) as e:
            self.client._request("GET", "/validate/list-sanctions")
        self.assertEqual(e.exception.status, 405)

    def test_connection_failure(self):
        with self.assertRaises(ConnectionFailed):
            TinComply(KEY, base_url="http://127.0.0.1:1", timeout=2).screen_sanctions("ACME")

    def test_pending_helpers(self):
        done = self.client.tin_match("123456789", "ACME")
        self.assertTrue(is_complete(done))
        self.assertEqual(pending_services(done), [])
        self.assertIs(irs_match(done), True)
        waiting = self.client.tin_match("123456789", "PENDING CO")
        self.assertFalse(is_complete(waiting))
        self.assertEqual(pending_services(waiting), ["irs-tin-name-matching"])
        self.assertIsNone(irs_match(waiting))
        self.assertIsNone(irs_match({}))

    def test_wait_for_result(self):
        done = self.client.tin_match("123456789", "ACME")
        before = len(Handler.calls)
        self.assertIs(self.client.wait_for_result(done), done)
        self.assertEqual(len(Handler.calls), before)  # already complete: no call

        waiting = self.client.tin_match("123456789", "PENDING CO")
        final = self.client.wait_for_result(waiting, timeout=10, interval=0.01)
        self.assertEqual(final["irsTinNameMatchingResult"]["result"], 3)
        self.assertIs(irs_match(final), False)
        self.assertEqual(Handler.details_calls, 2)

        with self.assertRaises(ResultPending) as e:
            self.client.wait_for_result("never", timeout=0.05, interval=0.02)
        self.assertEqual(e.exception.pending, ["irs-tin-name-matching"])
        self.assertEqual(e.exception.response["id"], "never")


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.old = os.environ.get("TINCOMPLY_API_KEY")
        os.environ["TINCOMPLY_API_KEY"] = KEY

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        if cls.old is None:
            os.environ.pop("TINCOMPLY_API_KEY", None)
        else:
            os.environ["TINCOMPLY_API_KEY"] = cls.old

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli(["--base-url", self.url, *args])
        return code, out.getvalue(), err.getvalue()

    def test_commands(self):
        Handler.calls.clear()
        code, out, _ = self.run_cli("sanctions", "--name", "ACME SUPPLY LLC")
        self.assertEqual((code, json.loads(out)["id"]), (0, "abc"))
        code, out, _ = self.run_cli("--compact", "tin-match", "--tin", "123456789", "--name", "ACME")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 1)
        code, out, _ = self.run_cli("validate", "--services", "list-sanctions, irs-tin-name-matching", "--name", "ACME", "--city", "Austin")
        self.assertEqual(json.loads(out)["request"], {"city": "Austin", "name": "ACME", "requestedServices": ["list-sanctions", "irs-tin-name-matching"]})
        code, out, _ = self.run_cli("status")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("status", "--compact")
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("history", "--count", "5")
        self.assertEqual(Handler.calls[-1][3], {"count": 5})

    def test_failures_exit_non_zero(self):
        code, out, err = self.run_cli("details", "--id", "missing")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("could not be found", err)
        Handler.details_calls = -100  # never completes within the wait
        code, out, err = self.run_cli("--wait", "0.05", "tin-match", "--tin", "123456789", "--name", "PENDING CO")
        self.assertEqual(code, 3)
        self.assertIn("Still waiting", err)

    def test_no_command_prints_help(self):
        code, out, _ = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("tin-match", out)


if __name__ == "__main__":
    unittest.main()
