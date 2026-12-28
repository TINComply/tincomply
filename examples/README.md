<p align="center"><img src="../assets/examples.svg" alt="TIN Comply API examples in cURL, Python, JavaScript, C#, Go, Java, PHP, Ruby, Rust and PowerShell" width="100%"></p>

# Examples

Two kinds of example live here:

- **Basics, in ten languages.** One short file per language that runs an IRS TIN match, screens a name against sanctions lists and prints the service status.
- **[Recipes](recipes/).** Complete tasks such as onboarding a vendor or checking a whole CSV file.

## Before you run anything

1. [Create a TIN Comply account](https://www.tincomply.com/signup) and add an API key under **Admin > API Key Management**.
2. Put the key in an environment variable:

```sh
export TINCOMPLY_API_KEY="your-key"       # macOS, Linux
$env:TINCOMPLY_API_KEY = "your-key"       # Windows PowerShell
```

## Basics

Run these from the `examples` folder.

| Language | File | Run | Needs |
|---|---|---|---|
| cURL | [`curl/examples.sh`](curl/examples.sh) | `sh curl/examples.sh` | cURL |
| Python | [`python/example.py`](python/example.py) | `python python/example.py` | `pip install tincomply` |
| JavaScript | [`javascript/example.mjs`](javascript/example.mjs) | `node javascript/example.mjs` | `npm install tincomply` |
| C# | [`csharp/Program.cs`](csharp/Program.cs) | `dotnet run --project csharp` | .NET 8 or later |
| Go | [`go/main.go`](go/main.go) | `go run go/main.go` | Standard library only |
| Java | [`java/Example.java`](java/Example.java) | `java java/Example.java` | Java 11 or later, standard library only |
| PHP | [`php/example.php`](php/example.php) | `php php/example.php` | The curl extension |
| Ruby | [`ruby/example.rb`](ruby/example.rb) | `ruby ruby/example.rb` | Standard library only |
| Rust | [`rust/src/main.rs`](rust/src/main.rs) | `cargo run --manifest-path rust/Cargo.toml` | `reqwest` and `serde_json` |
| PowerShell | [`powershell/example.ps1`](powershell/example.ps1) | `pwsh powershell/example.ps1` | PowerShell 5.1 or later |

The Python, JavaScript and C# examples use the TIN Comply library. The others call the API directly over HTTPS, so you can see exactly what is sent.

Go, Java and PHP also have a library version of the same example:

| Language | Folder | Run | Library |
|---|---|---|---|
| Go | [`go/library/`](go/library/) | `cd go/library && go run .` | [tincomply-go](https://github.com/TINComply/tincomply-go) |
| Java | [`java/library/`](java/library/) | `cd java/library && mvn -q compile exec:java` | [tincomply-java](https://github.com/TINComply/tincomply-java) |
| PHP | [`php/library/`](php/library/) | `cd php/library && composer install && php example.php` | [tincomply-php](https://github.com/TINComply/tincomply-php) |

### What you will see

```text
IRS TIN match: TIN and Name combination matches IRS EIN records
Sanctions screening: 2 possible match(es)
irs-tin-name-matching: Operational
company-name-lookup-by-ein: Operational
address-validation: Operational
...
```

Each run uses two checks. The names and numbers are the samples from the API reference.

### The request, in any language

Every call is an HTTPS POST with your key in the `X-API-Key` header and a JSON body:

```http
POST https://www.tincomply.com/api/v1/validate/irs-tin-name-matching
X-API-Key: your-key
Content-Type: application/json

{"tin": "13-0871985", "name": "International Business Machines Corp"}
```

```json
{
  "id": "cwWX8sZHNEyZZVflHztsbgO4",
  "request": { "tin": "XXXXX1985", "name": "INTERNATIONAL BUSINESS MACHINES CORP" },
  "irsTinNameMatchingResult": {
    "result": 7,
    "message": "TIN and Name combination matches IRS EIN records",
    "completed": true
  }
}
```

If `completed` is `false`, the source was unavailable: keep the `id` and call `request-details` with it later.

## Recipes

| Recipe | Python | JavaScript | What it shows |
|---|---|---|---|
| Vendor onboarding | [`vendor_onboarding.py`](recipes/python/vendor_onboarding.py) | [`vendor-onboarding.mjs`](recipes/javascript/vendor-onboarding.mjs) | Three services in one check, then an approve or review decision |
| Check a CSV of vendors | [`screen_csv.py`](recipes/python/screen_csv.py) | | Read [`vendors.csv`](recipes/vendors.csv), check every row, write a results file |
| Results that are not ready | [`pending_results.py`](recipes/python/pending_results.py) | | Keep the check id and pick up the final answer later |
| Server endpoint | | [`express-endpoint.mjs`](recipes/javascript/express-endpoint.mjs) | Keep your API key on the server and return only what the browser needs |

See [`recipes/`](recipes/) for how to run them and what each prints.

For every endpoint and field, see the [API reference](https://www.tincomply.com/help-center/api).
