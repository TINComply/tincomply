<p align="center"><a href="https://github.com/TINComply/tincomply"><img src="https://raw.githubusercontent.com/TINComply/tincomply/main/assets/header.svg?v=2" alt="TIN Comply API client libraries" width="100%"></a></p>

# tincomply for PHP

Official PHP client for the [TIN Comply API](https://www.tincomply.com/help-center/api): IRS TIN and name matching, EIN lookup, sanctions and watchlist screening, address validation, and provider and carrier checks.

No dependencies beyond the curl and json extensions. PHP 8.1 or later.

```sh
composer require tincomply/tincomply
```

## Use

Create an API key in the TIN Comply portal under **Admin > API Key Management** and put it in the `TINCOMPLY_API_KEY` environment variable.

```php
<?php
require 'vendor/autoload.php';

use TinComply\Client;

$client = new Client(); // reads TINCOMPLY_API_KEY
$response = $client->tinMatch('13-0871985', 'International Business Machines Corp');

echo $response['irsTinNameMatchingResult']['message'], PHP_EOL;
echo 'Match: ', var_export(Client::irsMatch($response), true), PHP_EOL;
```

Every method returns the API's JSON response as an array.

| Method | What it does |
|---|---|
| `tinMatch($tin, $name)` | IRS TIN and name matching |
| `companyNameByEin($tin)` | The company name registered to an EIN |
| `einByCompanyName($name)` | Candidate companies, with masked EINs, for a name |
| `revealEin($id, $resultId)` | The full EIN of one candidate |
| `validateAddress($address)` | USPS address validation; pass the parts as an array, or one line |
| `companyDetails($name, $address)` | Company details by name, address or both |
| `screenSanctions($name)` | OFAC SDN and 330+ other sanctions and watchlists |
| `validateGiin($giin)` | FATCA GIIN validation |
| `validateLei($lei)` | Legal Entity Identifier validation |
| `npiLookup($npi, $name)` | NPI registry lookup |
| `medicareEnrollment($npi)` | Medicare enrollment and opt-out status |
| `carrier($dot)` | FMCSA motor carrier verification |
| `validate($fields, $services)` | Several services in one check |
| `requestDetails($id)` | A check you already ran |
| `history($page, $count, $search, $includeApi)` | Past checks, newest first |
| `status()`, `serviceStatus($service)` | Service status, no key needed |

## Several services in one check

```php
$response = $client->validate(
    ['tin' => '13-0871985', 'name' => 'International Business Machines Corp'],
    ['irs-tin-name-matching', 'list-sanctions']
);
```

## When a result is not ready

If a source such as the IRS is unavailable, the result comes back with `completed` false and TIN Comply retries it. Keep the id and ask again later.

```php
use TinComply\ResultPendingException;

try {
    $response = $client->waitForResult($response, timeout: 300, interval: 5);
} catch (ResultPendingException $e) {
    // still waiting on $e->pending; try again later with $e->response['id']
}
```

## Errors

| Status | Exception |
|---|---|
| 400 invalid request | `ValidationException` (problems by field in `$e->errors`) |
| 401 key missing, wrong or lacking permission | `AuthenticationException` |
| 404 id not found | `NotFoundException` |
| Any other error status | `ApiException` |
| API unreachable or timed out | `ConnectionException` |

All of them extend `TinComply\TinComplyException`.

## Tests

```sh
php php/tests/run.php
```

The tests run against a local stub server and never call the real API.

## License

[MIT](../LICENSE)
