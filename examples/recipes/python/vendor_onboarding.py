"""Vendor onboarding: one check that runs TIN matching, sanctions screening and
address validation together, then a simple pass or review decision.

    pip install tincomply
    python vendor_onboarding.py
"""
from tincomply import TinComply, irs_match

client = TinComply()  # reads TINCOMPLY_API_KEY

vendor = {
    "tin": "13-0871985",
    "name": "International Business Machines Corp",
    "address": "1 New Orchard Rd, Armonk NY 10504",
}

# One call, one check, three services.
response = client.validate(
    ["irs-tin-name-matching", "list-sanctions", "address-validation"], **vendor
)
# If the IRS was unavailable, wait for the final answer (up to 5 minutes).
response = client.wait_for_result(response, timeout=300)

tin_ok = irs_match(response) is True
sanctions_hits = response["listSanctionsMatchResult"].get("results") or []
address = response["addressValidationResult"]
address_ok = address.get("found", False)

print("TIN and name match: ", "yes" if tin_ok else "no", "-", response["irsTinNameMatchingResult"]["message"])
print("Sanctions screening:", f"{len(sanctions_hits)} possible match(es)")
print("Address:            ", "confirmed by USPS" if address_ok else "not confirmed by USPS",
      "-", address.get("street", ""), address.get("city", ""), address.get("state", ""), address.get("zip5", ""))

if tin_ok and address_ok and not sanctions_hits:
    print("Decision: approve")
else:
    print("Decision: send to review. Check id:", response["id"])
