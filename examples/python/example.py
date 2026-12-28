"""TIN Comply API with the tincomply package.  pip install tincomply"""
from tincomply import TinComply, TinComplyError, irs_match, is_complete

client = TinComply()  # reads TINCOMPLY_API_KEY

try:
    response = client.tin_match("13-0871985", "International Business Machines Corp")
    if not is_complete(response):
        # The IRS was unavailable. TIN Comply retries; wait for the final answer.
        response = client.wait_for_result(response, timeout=300)
    result = response["irsTinNameMatchingResult"]
    print("IRS TIN match:", result["message"], "| match:", irs_match(response))

    response = client.screen_sanctions("Acme Supply LLC")
    hits = response["listSanctionsMatchResult"].get("results", [])
    print("Sanctions screening:", len(hits), "possible match(es)")

    for service, state in client.status().items():
        if isinstance(state, dict):
            print(f"{service}: {state['message']}")
except TinComplyError as error:
    raise SystemExit(f"TIN Comply error: {error}")
