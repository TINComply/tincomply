<p align="center"><a href="examples/"><img src="assets/examples.svg" alt="TIN Comply API examples in cURL, Python, JavaScript, C#, Go, Java, PHP, Ruby, Rust and PowerShell" width="100%"></a></p>

<p align="center">
  <a href="https://pypi.org/project/tincomply/"><img src="https://img.shields.io/pypi/v/tincomply?label=PyPI&color=008496&logo=pypi&logoColor=white&v=2" alt="PyPI version"></a>
  <a href="https://www.npmjs.com/package/tincomply"><img src="https://img.shields.io/npm/v/tincomply?label=npm&color=008496&logo=npm" alt="npm version"></a>
  <a href="https://www.nuget.org/packages/TinComply"><img src="https://img.shields.io/nuget/v/TinComply?label=NuGet&color=008496&logo=nuget" alt="NuGet version"></a>
  <a href="https://central.sonatype.com/artifact/com.tincomply/tincomply"><img src="https://img.shields.io/maven-central/v/com.tincomply/tincomply?label=Maven%20Central&color=008496&logo=apachemaven&logoColor=white" alt="Maven Central version"></a>
  <a href="https://pkg.go.dev/github.com/TINComply/tincomply-go"><img src="https://img.shields.io/github/v/tag/TINComply/tincomply-go?label=Go&color=008496&logo=go&logoColor=white" alt="Go module version"></a>
  <a href="https://packagist.org/packages/tincomply/tincomply"><img src="https://img.shields.io/packagist/v/tincomply/tincomply?label=Packagist&color=008496&logo=packagist&logoColor=white" alt="Packagist version"></a>
  <a href="https://github.com/TINComply/tincomply-api-examples/actions/workflows/tests.yml"><img src="https://github.com/TINComply/tincomply-api-examples/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-29D96B" alt="MIT license"></a>
</p>

# TIN Comply API: examples and developer resources

The starting point for developers using the [TIN Comply API](https://www.tincomply.com/help-center/api): IRS TIN and name matching, EIN lookup, sanctions and watchlist screening, address validation, and provider and carrier checks. Here you will find the official libraries, examples in ten languages, recipes for complete tasks and the OpenAPI description.

<p align="center">
  <a href="https://www.tincomply.com/help-center/api"><b>API reference</b></a> ·
  <a href="https://www.tincomply.com/signup"><b>Get an API key</b></a> ·
  <a href="examples/"><b>Examples</b></a> ·
  <a href="https://www.tincomply.com/status"><b>Service status</b></a>
</p>

<p align="center">
  <a href="https://www.tincomply.com/help-center/api-irs-tin-name-matching"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/tin-matching-dark.svg"><img src="assets/checks/tin-matching.svg" alt="IRS TIN matching: Confirm a TIN and name with the IRS" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-company-ein-lookup-by-name"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/ein-lookup-dark.svg"><img src="assets/checks/ein-lookup.svg" alt="EIN lookup: Find a company by EIN, or an EIN by name" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-list-sanctions"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/sanctions-dark.svg"><img src="assets/checks/sanctions.svg" alt="Sanctions screening: OFAC SDN and 330+ other watchlists" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-address-validation"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/address-dark.svg"><img src="assets/checks/address.svg" alt="Address validation: USPS standardization and confirmation" width="24%"></picture></a>
  <br>
  <a href="https://www.tincomply.com/help-center/api-company-details-lookup-by-name-address"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/company-details-dark.svg"><img src="assets/checks/company-details.svg" alt="Company details: Match a business by name and address" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-npi-registry"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/npi-medicare-dark.svg"><img src="assets/checks/npi-medicare.svg" alt="NPI and Medicare: Provider registry, enrollment, opt-out" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-fmcsa-carrier"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/carriers-dark.svg"><img src="assets/checks/carriers.svg" alt="FMCSA carriers: Operating authority, insurance, safety" width="24%"></picture></a>
  <a href="https://www.tincomply.com/help-center/api-legal-entity-identifier"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/checks/giin-lei-dark.svg"><img src="assets/checks/giin-lei.svg" alt="GIIN and LEI: FATCA and legal entity identifiers" width="24%"></picture></a>
</p>

<p align="center"><sub>Each card opens that check's page in the API reference.</sub></p>

## Examples in ten languages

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

## How it works

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg"><img src="assets/how-it-works.svg" alt="Your application calls a TIN Comply library, which calls the TIN Comply API, which checks IRS, sanctions, address and registry sources and returns one JSON response" width="100%"></picture></p>

One call from your server goes to the TIN Comply API, which checks the sources you asked for and returns a single JSON response.

## Libraries

Prefer a library to calling the API directly? There is an official one for each of these languages, each in its own repository.

| Language | Repository | Package | Install |
|---|---|---|---|
| Python 3.10+ | [tincomply-python](https://github.com/TINComply/tincomply-python) | `tincomply` on [PyPI](https://pypi.org/project/tincomply/) | `pip install tincomply` |
| JavaScript and TypeScript (Node 18+) | [tincomply-node](https://github.com/TINComply/tincomply-node) | `tincomply` on [npm](https://www.npmjs.com/package/tincomply) | `npm install tincomply` |
| .NET (8+ and .NET Standard 2.0) | [tincomply-dotnet](https://github.com/TINComply/tincomply-dotnet) | `TinComply` on [NuGet](https://www.nuget.org/packages/TinComply) | `dotnet add package TinComply` |
| Java 11+ | [tincomply-java](https://github.com/TINComply/tincomply-java) | `com.tincomply:tincomply` on [Maven Central](https://central.sonatype.com/artifact/com.tincomply/tincomply) | `implementation 'com.tincomply:tincomply:0.1.2'` |
| Go 1.21+ | [tincomply-go](https://github.com/TINComply/tincomply-go) | Go module | `go get github.com/TINComply/tincomply-go` |
| PHP 8.1+ | [tincomply-php](https://github.com/TINComply/tincomply-php) | `tincomply/tincomply` on [Packagist](https://packagist.org/packages/tincomply/tincomply) | `composer require tincomply/tincomply` |

None of the libraries has third-party dependencies, and the Python and JavaScript packages include the `tincomply` command-line tool.

Each library's README has its quick start, the full list of calls and how errors are reported. All six make the same calls and return the API's JSON response unchanged.

## Keep your key on the server

Call the API from your back end. A key placed in a web page or mobile app is visible to anyone who uses it. See [SECURITY.md](SECURITY.md).

## OpenAPI and Postman

- [`openapi/openapi.json`](openapi/) is the OpenAPI 3 description of the API. Use it to generate a client in a language not covered here, or load it into an AI coding tool. The live copy is at https://www.tincomply.com/help-center/api/openapi.json.
- The [TIN Comply API workspace on Postman](https://www.postman.com/tincomply-api/tin-comply-api/overview) has every request ready to send: fork the collection, set the `apiKey` variable and run it. The same collection is available as a [file](https://www.tincomply.com/help-center/api/tin-comply-api.postman_collection.json).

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

## In this repository

| Folder | Contents |
|---|---|
| [`examples/`](examples/) | A complete example in each of ten languages |
| [`examples/recipes/`](examples/recipes/) | Complete tasks, such as vendor onboarding and checking a CSV of vendors |
| [`openapi/`](openapi/) | The OpenAPI description of the API |

The libraries themselves are in their own repositories, listed under [Libraries](#libraries).

## Help

- API reference: https://www.tincomply.com/help-center/api
- Service status: https://www.tincomply.com/status
- Questions about the API or these libraries: dev@tincomply.com
- Bugs in a library: open an issue in that library's repository. Anything else: [open an issue here](https://github.com/TINComply/tincomply-api-examples/issues)

## License

[MIT](LICENSE)
