# Recipes

Complete tasks built with the TIN Comply libraries. Set `TINCOMPLY_API_KEY` first, then install the library for the language you are using (`pip install tincomply` or `npm install tincomply`).

## Vendor onboarding

Runs IRS TIN matching, sanctions screening and address validation in **one check**, waits if the IRS answer is late, and prints a decision.

```sh
python python/vendor_onboarding.py
node javascript/vendor-onboarding.mjs
```

```text
TIN and name match:  yes - TIN and Name combination matches IRS EIN records
Sanctions screening: 1 possible match(es)
Address:             not confirmed by USPS - 1 NEW ORCHARD RD ARMONK NY 10504
Decision: send to review. Check id: cwWX8sZHNEyZZVflHztsbgO4
```

A sanctions result is a list of *possible* matches by name. Review each one before acting on it.

## Check a CSV of vendors

Reads [`vendors.csv`](vendors.csv) (columns `vendor_id`, `name`, `tin`), checks every row and writes `results.csv`. One check per row. A row that fails is recorded and the file carries on.

```sh
cd python
python screen_csv.py ../vendors.csv results.csv
```

```text
V-1001: TIN match True, 1 sanctions hit(s)
V-1002: TIN match False, 2 sanctions hit(s)
Wrote results.csv
```

For large files, TIN Comply also offers bulk file processing in the portal.

## Results that are not ready

Shows what to do when a result has `completed: false`: store the check id, let the library wait, or come back later with `request_details`.

```sh
python python/pending_results.py
```

## Server endpoint

A small web server with one route, `POST /check-vendor`. Your front end calls it; only the server holds the API key and talks to TIN Comply.

```sh
node javascript/express-endpoint.mjs
curl -X POST localhost:3000/check-vendor -H "Content-Type: application/json" -d '{"tin": "13-0871985", "name": "International Business Machines Corp"}'
```

```json
{"checkId":"cwWX8sZHNEyZZVflHztsbgO4","tinMatch":true,"sanctionsHits":1}
```
