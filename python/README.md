<p align="center"><a href="https://github.com/TINComply/tincomply"><img src="https://raw.githubusercontent.com/TINComply/tincomply/main/assets/header.svg?v=2" alt="TIN Comply API client libraries" width="100%"></a></p>

# tincomply

Official Python client for the [TIN Comply API](https://www.tincomply.com/help-center/api): IRS TIN and name matching, EIN lookup, sanctions and watchlist screening, address validation, and provider and carrier checks.

No dependencies. Python 3.10 or later.

```sh
pip install tincomply
```

## Use

Create an API key in the TIN Comply portal under **Admin > API Key Management** and put it in the `TINCOMPLY_API_KEY` environment variable.

```python
from tincomply import TinComply, irs_match

client = TinComply()  # reads TINCOMPLY_API_KEY
response = client.tin_match("13-0871985", "International Business Machines Corp")

print(response["irsTinNameMatchingResult"]["message"])
print("Match:", irs_match(response))
```

Every method returns the API's JSON response as a `dict`.

| Method | What it does |
|---|---|
| `tin_match(tin, name)` | IRS TIN and name matching |
| `company_name_by_ein(tin)` | Company name lookup by EIN |
| `ein_by_company_name(name)` | EIN lookup by company name |
| `reveal_ein(id, result_id)` | Reveal the EIN of one lookup candidate |
| `validate_address(street, city=, state=, zip5=)` or `validate_address(address=)` | USPS address validation |
| `company_details(name, street=, city=, ...)` | Company details by name and address |
| `screen_sanctions(name)` | Sanctions and watchlist screening |
| `validate_giin(giin)` | FATCA GIIN validation |
| `validate_lei(lei)` | Legal Entity Identifier validation |
| `npi_lookup(npi, name=None)` | NPI registry lookup |
| `medicare_enrollment(npi)` | Medicare enrollment and opt-out |
| `carrier(dot)` | FMCSA motor carrier verification |
| `validate(services, **fields)` | Several services in one check |
| `request_details(id)` | A check you already ran |
| `history(page=, count=, search=, include_api=)` | Past checks |
| `wait_for_result(response_or_id, timeout=300)` | Wait for a result that was not ready |
| `status()`, `service_status(service)` | Service status, no key needed |

## Results that are not ready

When an upstream source such as the IRS is unavailable, a result has `completed: false` and TIN Comply retries it.

```python
from tincomply import is_complete

if not is_complete(response):
    response = client.wait_for_result(response, timeout=300)
```

## Errors

```python
from tincomply import ApiError, AuthenticationError, ValidationError

try:
    client.screen_sanctions("Acme Supply LLC")
except ValidationError as error:      # 400
    print(error.errors)               # problems by field
except AuthenticationError as error:  # 401
    print(error)
except ApiError as error:             # anything else the API returned
    print(error.status, error.body)
```

`NotFoundError` (404), `ConnectionFailed` (API unreachable) and `ResultPending` (wait timed out) complete the set. All derive from `TinComplyError`.

## Command line

```sh
tincomply tin-match --tin 13-0871985 --name "International Business Machines Corp"
tincomply sanctions --name "Acme Supply LLC"
tincomply validate --services irs-tin-name-matching,list-sanctions --tin 13-0871985 --name "International Business Machines Corp"
tincomply --wait 120 tin-match --tin 13-0871985 --name "International Business Machines Corp"
tincomply status
tincomply --help
```

Output is the JSON response. The exit code is 0 on success, 1 on an API error and 3 when `--wait` ran out.

## More

Source, examples in other languages and the OpenAPI description: https://github.com/TINComply/tincomply

MIT license.
