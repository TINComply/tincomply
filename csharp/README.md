<p align="center"><a href="https://github.com/TINComply/tincomply"><img src="https://raw.githubusercontent.com/TINComply/tincomply/main/assets/header.svg?v=2" alt="TIN Comply API client libraries" width="100%"></a></p>

# TinComply

Official .NET client for the [TIN Comply API](https://www.tincomply.com/help-center/api): IRS TIN and name matching, EIN lookup, sanctions and watchlist screening, address validation, and provider and carrier checks.

Targets .NET 8 and .NET Standard 2.0.

```sh
dotnet add package TinComply
```

## Use

Create an API key in the TIN Comply portal under **Admin > API Key Management** and put it in the `TINCOMPLY_API_KEY` environment variable.

```csharp
using TinComply;

using var client = new TinComplyClient(); // reads TINCOMPLY_API_KEY
var response = await client.TinMatchAsync("13-0871985", "International Business Machines Corp");

Console.WriteLine(response.GetProperty("irsTinNameMatchingResult").GetProperty("message"));
Console.WriteLine($"Match: {TinComplyClient.IrsMatch(response)}");
```

Every method returns the API's JSON response as a `System.Text.Json.JsonElement`. Pass your own `HttpClient` as the third constructor argument to use `IHttpClientFactory`.

| Method | What it does |
|---|---|
| `TinMatchAsync(tin, name)` | IRS TIN and name matching |
| `CompanyNameByEinAsync(tin)` | Company name lookup by EIN |
| `EinByCompanyNameAsync(name)` | EIN lookup by company name |
| `RevealEinAsync(id, resultId)` | Reveal the EIN of one lookup candidate |
| `ValidateAddressAsync(new Address { ... })` | USPS address validation |
| `CompanyDetailsAsync(name, address)` | Company details by name and address |
| `ScreenSanctionsAsync(name)` | Sanctions and watchlist screening |
| `ValidateGiinAsync(giin)` | FATCA GIIN validation |
| `ValidateLeiAsync(lei)` | Legal Entity Identifier validation |
| `NpiLookupAsync(npi, name)` | NPI registry lookup |
| `MedicareEnrollmentAsync(npi)` | Medicare enrollment and opt-out |
| `CarrierAsync(dot)` | FMCSA motor carrier verification |
| `ValidateAsync(fields, services)` | Several services in one check |
| `RequestDetailsAsync(id)` | A check you already ran |
| `HistoryAsync(page, count, search, includeApi)` | Past checks |
| `WaitForResultAsync(response)` | Wait for a result that was not ready |
| `StatusAsync()`, `ServiceStatusAsync(service)` | Service status, no key needed |

## Results that are not ready

```csharp
if (!TinComplyClient.IsComplete(response))
    response = await client.WaitForResultAsync(response, TimeSpan.FromMinutes(5));
```

## Errors

`ValidationException` (400, with `Errors` by field), `AuthenticationException` (401), `NotFoundException` (404), `ApiException` (any other status), `ConnectionFailedException` and `ResultPendingException`. All derive from `TinComplyException`.

## More

Source, examples in other languages and the OpenAPI description: https://github.com/TINComply/tincomply

MIT license.
