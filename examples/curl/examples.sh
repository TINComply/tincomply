#!/bin/sh
# TIN Comply API with cURL. Set TINCOMPLY_API_KEY first.
BASE="https://www.tincomply.com/api/v1"

echo "== IRS TIN and name matching"
curl -s -X POST "$BASE/validate/irs-tin-name-matching" \
  -H "X-API-Key: $TINCOMPLY_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{"tin": "13-0871985", "name": "International Business Machines Corp"}'
echo

echo "== Sanctions and watchlist screening"
curl -s -X POST "$BASE/validate/list-sanctions" \
  -H "X-API-Key: $TINCOMPLY_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{"name": "Acme Supply LLC"}'
echo

echo "== Service status (no key needed)"
curl -s "$BASE/status" -H "Accept: application/json"
echo

# More calls, each one check unless noted:
#
# Several services in one check:
#   curl -s -X POST "$BASE/validate" -H "X-API-Key: $TINCOMPLY_API_KEY" -H "Content-Type: application/json" \
#     -d '{"tin": "13-0871985", "name": "International Business Machines Corp", "requestedServices": ["irs-tin-name-matching", "list-sanctions"]}'
#
# Address validation:
#   curl -s -X POST "$BASE/validate/address-validation" -H "X-API-Key: $TINCOMPLY_API_KEY" -H "Content-Type: application/json" \
#     -d '{"street": "1600 Pennsylvania Ave NW", "city": "Washington", "state": "DC", "zip5": "20500"}'
#
# A check you already ran (no check used; needs the History permission):
#   curl -s -X POST "$BASE/request-details" -H "X-API-Key: $TINCOMPLY_API_KEY" -H "Content-Type: application/json" \
#     -d '{"id": "THE-ID-FROM-A-RESPONSE"}'
