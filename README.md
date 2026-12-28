<p align="center">
  <a href="https://www.tincomply.com/help-center/api"><img src="assets/header.svg" alt="TIN Comply API client libraries for Python, JavaScript and .NET" width="100%"></a>
</p>

<p align="center">
  <a href="https://pypi.org/project/tincomply/"><img src="https://img.shields.io/pypi/v/tincomply?label=PyPI&color=008496&logo=pypi&logoColor=white&v=2" alt="PyPI version"></a>
  <a href="https://www.npmjs.com/package/tincomply"><img src="https://img.shields.io/npm/v/tincomply?label=npm&color=008496&logo=npm" alt="npm version"></a>
  <a href="https://www.nuget.org/packages/TinComply"><img src="https://img.shields.io/nuget/v/TinComply?label=NuGet&color=008496&logo=nuget" alt="NuGet version"></a>
  <a href="https://central.sonatype.com/artifact/com.tincomply/tincomply"><img src="https://img.shields.io/maven-central/v/com.tincomply/tincomply?label=Maven%20Central&color=008496&logo=apachemaven&logoColor=white" alt="Maven Central version"></a>
  <a href="https://pkg.go.dev/github.com/TINComply/tincomply-go"><img src="https://img.shields.io/github/v/tag/TINComply/tincomply-go?label=Go&color=008496&logo=go&logoColor=white" alt="Go module version"></a>
  <a href="https://packagist.org/packages/tincomply/tincomply"><img src="https://img.shields.io/packagist/v/tincomply/tincomply?label=Packagist&color=008496&logo=packagist&logoColor=white" alt="Packagist version"></a>
  <a href="https://github.com/TINComply/tincomply/actions/workflows/tests.yml"><img src="https://github.com/TINComply/tincomply/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-29D96B" alt="MIT license"></a>
</p>

# TIN Comply API client libraries

Official client libraries, a command-line tool and examples for the [TIN Comply API](https://www.tincomply.com/help-center/api): IRS TIN and name matching, EIN lookup, sanctions and watchlist screening, address validation, and provider and carrier checks.

<p align="center">
  <a href="https://www.tincomply.com/help-center/api"><b>API reference</b></a> ·
  <a href="https://www.tincomply.com/signup"><b>Get an API key</b></a> ·
  <a href="examples/"><b>Examples</b></a> ·
  <a href="https://www.tincomply.com/status"><b>Service status</b></a>
</p>

<p align="center">
  <a href="https://www.tincomply.com/help-center/api-irs-tin-name-matching"><img src="assets/checks/tin-matching.svg" alt="IRS TIN matching: Confirm a TIN and name with the IRS" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-company-ein-lookup-by-name"><img src="assets/checks/ein-lookup.svg" alt="EIN lookup: Find a company by EIN, or an EIN by name" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-list-sanctions"><img src="assets/checks/sanctions.svg" alt="Sanctions screening: OFAC SDN and 330+ other watchlists" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-address-validation"><img src="assets/checks/address.svg" alt="Address validation: USPS standardization and confirmation" width="24%"></a>
  <br>
  <a href="https://www.tincomply.com/help-center/api-company-details-lookup-by-name-address"><img src="assets/checks/company-details.svg" alt="Company details: Match a business by name and address" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-npi-registry"><img src="assets/checks/npi-medicare.svg" alt="NPI and Medicare: Provider registry, enrollment, opt-out" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-fmcsa-carrier"><img src="assets/checks/carriers.svg" alt="FMCSA carriers: Operating authority, insurance, safety" width="24%"></a>
  <a href="https://www.tincomply.com/help-center/api-legal-entity-identifier"><img src="assets/checks/giin-lei.svg" alt="GIIN and LEI: FATCA and legal entity identifiers" width="24%"></a>
</p>

<p align="center"><sub>Each card opens that check's page in the API reference.</sub></p>

## Contents

[Install](#install) · [What teams use it for](#what-teams-use-it-for) · [Examples in ten languages](#examples-in-ten-languages) · [Get an API key](#get-an-api-key) · [Quick start](#quick-start) · [How it works](#how-it-works) · [What you can call](#what-you-can-call) · [Results that are not ready](#when-a-result-is-not-ready) · [Errors](#errors) · [AI assistants](#ai-assistants) · [OpenAPI and Postman](#openapi-and-postman) · [Repositories](#repositories)

## Install

| Language | Repository | Package | Install |
|---|---|---|---|
| Python 3.10+ | [tincomply-python](https://github.com/TINComply/tincomply-python) | `tincomply` on [PyPI](https://pypi.org/project/tincomply/) | `pip install tincomply` |
| JavaScript and TypeScript (Node 18+) | [tincomply-node](https://github.com/TINComply/tincomply-node) | `tincomply` on [npm](https://www.npmjs.com/package/tincomply) | `npm install tincomply` |
| .NET (8+ and .NET Standard 2.0) | [tincomply-dotnet](https://github.com/TINComply/tincomply-dotnet) | `TinComply` on [NuGet](https://www.nuget.org/packages/TinComply) | `dotnet add package TinComply` |
| Java 11+ | [tincomply-java](https://github.com/TINComply/tincomply-java) | `com.tincomply:tincomply` on [Maven Central](https://central.sonatype.com/artifact/com.tincomply/tincomply) | `implementation 'com.tincomply:tincomply:0.1.1'` |
| Go 1.21+ | [tincomply-go](https://github.com/TINComply/tincomply-go) | Go module | `go get github.com/TINComply/tincomply-go` |
| PHP 8.1+ | [tincomply-php](https://github.com/TINComply/tincomply-php) | `tincomply/tincomply` on [Packagist](https://packagist.org/packages/tincomply/tincomply) | `composer require tincomply/tincomply` |

None of the libraries has third-party dependencies, and the Python and JavaScript packages include the `tincomply` command-line tool.

## What teams use it for

| Task | Checks used | Who runs it |
|---|---|---|
| **Vendor and supplier onboarding** | TIN verification against the IRS, OFAC and sanctions screening, USPS address validation, in one call | [Accounts payable](https://www.tincomply.com/industries/accounts-payable-vendor-management) and [procurement](https://www.tincomply.com/industries/procurement-vendor-management) |
| **W-9 validation and 1099 filing** | IRS TIN and name matching before you file, to prevent B-notices (CP2100), penalties and backup withholding | [Tax compliance](https://www.tincomply.com/industries/tax-compliance) and [payroll](https://www.tincomply.com/industries/payroll-hr) |
| **KYB at account opening** | EIN verification, company details, sanctions and watchlist screening, GIIN and LEI validation | [Banks and lenders](https://www.tincomply.com/industries/banking-financial-services), [fintech and crypto](https://www.tincomply.com/industries/crypto-fintech) |
| **Contractor and seller signup** | TIN matching at signup for 1099-NEC and 1099-K payees | [Gig platforms and marketplaces](https://www.tincomply.com/industries/gig-economy-1099-workforce) |
| **Provider verification** | NPI registry lookup, Medicare enrollment and opt-out status | [Healthcare](https://www.tincomply.com/industries/healthcare-medical-services) |
| **Carrier vetting** | FMCSA operating authority, insurance and safety by USDOT number | [Logistics and freight](https://www.tincomply.com/industries/logistics-supply-chain) |

Every check is recorded in your account's request history, which gives you the audit trail for each decision. See [all industries](https://www.tincomply.com/industries).

## Examples in ten languages

<p align="center"><a href="examples/"><img src="assets/examples.svg" alt="TIN Comply API examples in cURL, Python, JavaScript, C#, Go, Java, PHP, Ruby, Rust and PowerShell" width="100%"></a></p>

Not using one of the libraries? You do not need a library. Every example below is one short file that calls the API directly, so you can copy it into your project.

<table align="center">
  <tr>
    <td align="center" width="150"><a href="examples/curl/examples.sh"><b>cURL</b></a></td>
    <td align="center" width="150"><a href="examples/python/example.py"><b>Python</b></a></td>
    <td align="center" width="150"><a href="examples/javascript/example.mjs"><b>JavaScript</b></a></td>
    <td align="center" width="150"><a href="examples/csharp/Program.cs"><b>C#</b></a></td>
    <td align="center" width="150"><a href="examples/go/main.go"><b>Go</b></a></td>
  </tr>
  <tr>
    <td align="center" width="150"><a href="examples/java/Example.java"><b>Java</b></a></td>
    <td align="center" width="150"><a href="examples/php/example.php"><b>PHP</b></a></td>
    <td align="center" width="150"><a href="examples/ruby/example.rb"><b>Ruby</b></a></td>
    <td align="center" width="150"><a href="examples/rust/src/main.rs"><b>Rust</b></a></td>
    <td align="center" width="150"><a href="examples/powershell/example.ps1"><b>PowerShell</b></a></td>
  </tr>
</table>

Beyond the basics, the [recipes](examples/recipes/) show complete tasks:

| Recipe | What it shows |
|---|---|
| [Vendor onboarding](examples/recipes/python/vendor_onboarding.py) ([JavaScript](examples/recipes/javascript/vendor-onboarding.mjs)) | TIN match, sanctions screening and address validation in one check, then an approve or review decision |
| [Check a CSV of vendors](examples/recipes/python/screen_csv.py) | Read a file, check every row, write a results file |
| [Results that are not ready](examples/recipes/python/pending_results.py) | Keep the check id and pick up the final answer later |
| [Server endpoint](examples/recipes/javascript/express-endpoint.mjs) | Keep your API key on the server and return only what the browser needs |

## Get an API key

1. [Create a TIN Comply account](https://www.tincomply.com/signup). A trial account includes free checks.
2. In the portal, open **Admin > API Key Management** and add a key with the **Validate** and **History** permissions.
3. Put it in the `TINCOMPLY_API_KEY` environment variable. Every library and the command-line tool read it from there.

## Quick start

**Python**

```python
from tincomply import TinComply, irs_match

client = TinComply()  # reads TINCOMPLY_API_KEY
response = client.tin_match("13-0871985", "International Business Machines Corp")

print(response["irsTinNameMatchingResult"]["message"])
print("Match:", irs_match(response))
```

**JavaScript**

```js
import { TinComply, irsMatch } from "tincomply";

const client = new TinComply(); // reads TINCOMPLY_API_KEY
const response = await client.tinMatch("13-0871985", "International Business Machines Corp");

console.log(response.irsTinNameMatchingResult.message);
console.log("Match:", irsMatch(response));
```

**C#**

```csharp
using TinComply;

using var client = new TinComplyClient(); // reads TINCOMPLY_API_KEY
var response = await client.TinMatchAsync("13-0871985", "International Business Machines Corp");

Console.WriteLine(response.GetProperty("irsTinNameMatchingResult").GetProperty("message"));
Console.WriteLine($"Match: {TinComplyClient.IrsMatch(response)}");
```

**Command line** (installed with the Python and JavaScript packages)

```sh
tincomply tin-match --tin 13-0871985 --name "International Business Machines Corp"
tincomply sanctions --name "Acme Supply LLC"
tincomply status
```

<p align="center"><img src="assets/terminal.svg" alt="The tincomply command running an IRS TIN match and printing the JSON result" width="100%"></p>

Without installing anything: `npx tincomply status` or `pipx run tincomply status`.

Quick starts for the other libraries: [Java](https://github.com/TINComply/tincomply-java#use), [Go](https://github.com/TINComply/tincomply-go#use), [PHP](https://github.com/TINComply/tincomply-php#use).

## How it works

<p align="center"><img src="assets/how-it-works.svg" alt="Your application calls a TIN Comply library, which calls the TIN Comply API, which checks IRS, sanctions, address and registry sources and returns one JSON response" width="100%"></p>

One call from your server goes to the TIN Comply API, which checks the sources you asked for and returns a single JSON response.

## What you can call

| Check | Python | JavaScript | C# | Command |
|---|---|---|---|---|
| IRS TIN and name matching | `tin_match` | `tinMatch` | `TinMatchAsync` | `tin-match` |
| Company name lookup by EIN | `company_name_by_ein` | `companyNameByEin` | `CompanyNameByEinAsync` | `company-name` |
| EIN lookup by company name | `ein_by_company_name` | `einByCompanyName` | `EinByCompanyNameAsync` | `ein-lookup` |
| Reveal an EIN from a lookup | `reveal_ein` | `revealEin` | `RevealEinAsync` | `reveal-ein` |
| USPS address validation | `validate_address` | `validateAddress` | `ValidateAddressAsync` | `address` |
| Company details by name and address | `company_details` | `companyDetails` | `CompanyDetailsAsync` | `company-details` |
| Sanctions and watchlist screening | `screen_sanctions` | `screenSanctions` | `ScreenSanctionsAsync` | `sanctions` |
| FATCA GIIN validation | `validate_giin` | `validateGiin` | `ValidateGiinAsync` | `giin` |
| Legal Entity Identifier validation | `validate_lei` | `validateLei` | `ValidateLeiAsync` | `lei` |
| NPI registry lookup | `npi_lookup` | `npiLookup` | `NpiLookupAsync` | `npi` |
| Medicare enrollment and opt-out | `medicare_enrollment` | `medicareEnrollment` | `MedicareEnrollmentAsync` | `medicare` |
| FMCSA motor carrier verification | `carrier` | `carrier` | `CarrierAsync` | `carrier` |
| Several services in one check | `validate` | `validate` | `ValidateAsync` | `validate` |
| A check you already ran | `request_details` | `requestDetails` | `RequestDetailsAsync` | `details` |
| Past checks | `history` | `history` | `HistoryAsync` | `history` |
| Service status (no key needed) | `status`, `service_status` | `status`, `serviceStatus` | `StatusAsync`, `ServiceStatusAsync` | `status` |

Every call returns the API's JSON response unchanged. The fields of each response are in the [API reference](https://www.tincomply.com/help-center/api) and in [`openapi/openapi.json`](openapi/openapi.json).

Some services must be enabled on your account. Calling one that is not returns a 400 that says so.

The [Java](https://github.com/TINComply/tincomply-java), [Go](https://github.com/TINComply/tincomply-go) and [PHP](https://github.com/TINComply/tincomply-php) libraries have the same calls, named in each language's style (`tinMatch`, `TinMatch`, `tinMatch`). Each repository's README lists them.

## Several services in one check

A call to `validate` uses one check, whether it runs one service or several.

```python
response = client.validate(
    ["irs-tin-name-matching", "list-sanctions", "address-validation"],
    tin="13-0871985",
    name="International Business Machines Corp",
    address="1 New Orchard Rd, Armonk NY 10504",
)
```

## When a result is not ready

Almost every result comes back in the same response. When an upstream source such as the IRS is unavailable, that service's result has `completed: false` and TIN Comply retries it automatically. Keep the response `id` and ask again later, or let the library wait for you:

```python
from tincomply import is_complete, pending_services

response = client.tin_match("13-0871985", "International Business Machines Corp")
if not is_complete(response):
    print("Waiting on:", pending_services(response))
    response = client.wait_for_result(response, timeout=300)  # polls request-details
```

`request_details` and `history` need a key with the History permission, and do not use a check.

## Errors

| Status | Python | JavaScript | C# |
|---|---|---|---|
| 400 invalid request | `ValidationError` | `ValidationError` | `ValidationException` |
| 401 key missing, wrong or lacking permission | `AuthenticationError` | `AuthenticationError` | `AuthenticationException` |
| 404 id not found | `NotFoundError` | `NotFoundError` | `NotFoundException` |
| Any other error status | `ApiError` | `ApiError` | `ApiException` |
| API unreachable or timed out | `ConnectionFailed` | `ConnectionFailed` | `ConnectionFailedException` |

Java, Go and PHP: see the Errors section of the [Java](https://github.com/TINComply/tincomply-java#errors), [Go](https://github.com/TINComply/tincomply-go#errors) and [PHP](https://github.com/TINComply/tincomply-php#errors) READMEs.

A validation error lists the problems by field:

```python
from tincomply import ValidationError

try:
    client.tin_match("123456789", "Acme Supply LLC")
except ValidationError as error:
    print(error.errors)   # {"tin": ["TIN is invalid."]}
```

## Keep your key on the server

Call the API from your back end. A key placed in a web page or mobile app is visible to anyone who uses it. See [SECURITY.md](SECURITY.md).

## AI assistants

TIN Comply also runs an MCP server, so Claude, ChatGPT, Cursor and other AI assistants can run the same checks when you ask in plain language, for example "run a TIN match on this W-9 and screen the vendor against sanctions".

- **Connect:** add a custom connector in your assistant and paste `https://www.tincomply.com/mcp`. There is nothing to install and no API key to paste.
- **Authorization:** OAuth 2.1 with PKCE. You sign in on a TIN Comply page, approve what the assistant may do, and can revoke the connection at any time.
- **Records:** calls use your account's checks and appear in the same request history as API calls.

Details: [Connect AI assistants to TIN Comply](https://www.tincomply.com/product/ai-connections).

## OpenAPI and Postman

- [`openapi/openapi.json`](openapi/) is the OpenAPI 3 description of the API. Use it to generate a client in a language not covered here, or load it into an AI coding tool. The live copy is at https://www.tincomply.com/help-center/api/openapi.json.
- The [TIN Comply API workspace on Postman](https://www.postman.com/tincomply-api/tin-comply-api/overview) has every request ready to send: fork the collection, set the `apiKey` variable and run it. The same collection is available as a [file](https://www.tincomply.com/help-center/api/tin-comply-api.postman_collection.json).

## Repositories

Each library lives in its own repository, with its source, tests and releases. This repository is the starting point: the overview, the examples and the API description.

| Repository | Contents |
|---|---|
| [tincomply-python](https://github.com/TINComply/tincomply-python) | The Python library and command-line tool |
| [tincomply-node](https://github.com/TINComply/tincomply-node) | The JavaScript and TypeScript library and command-line tool |
| [tincomply-dotnet](https://github.com/TINComply/tincomply-dotnet) | The .NET library |
| [tincomply-java](https://github.com/TINComply/tincomply-java) | The Java library |
| [tincomply-go](https://github.com/TINComply/tincomply-go) | The Go module |
| [tincomply-php](https://github.com/TINComply/tincomply-php) | The PHP library |
| [`examples/`](examples/) (here) | Examples in ten languages, and recipes for complete tasks |
| [`openapi/`](openapi/) (here) | The OpenAPI description of the API |

## Help

- API reference: https://www.tincomply.com/help-center/api
- Service status: https://www.tincomply.com/status
- Questions about the API or these libraries: dev@tincomply.com
- Bugs in a library: open an issue in that library's repository. Anything else: [open an issue here](https://github.com/TINComply/tincomply/issues)

## License

[MIT](LICENSE)
