# Examples

Each folder holds one short, self-contained program that runs an IRS TIN match, screens a name against sanctions lists and prints the service status. They call the API directly over HTTPS, so you can see exactly what is sent, and most need nothing beyond the language's standard library.

Set your key first:

```sh
export TINCOMPLY_API_KEY="your-key"       # macOS, Linux
$env:TINCOMPLY_API_KEY = "your-key"       # Windows PowerShell
```

| Language | Run |
|---|---|
| [cURL](curl/) | `sh curl/examples.sh` |
| [Python](python/) | `python python/example.py` (uses the `tincomply` package) |
| [JavaScript](javascript/) | `node javascript/example.mjs` (uses the `tincomply` package) |
| [C#](csharp/) | `dotnet run --project csharp` (uses the `TinComply` package) |
| [Go](go/) | `go run go/main.go` |
| [Java](java/) | `java java/Example.java` (Java 11 or later) |
| [PHP](php/) | `php php/example.php` |
| [Ruby](ruby/) | `ruby ruby/example.rb` |
| [Rust](rust/) | `cargo run --manifest-path rust/Cargo.toml` (uses `reqwest` and `serde_json`) |
| [PowerShell](powershell/) | `pwsh powershell/example.ps1` |

Each run uses two checks. The names and numbers are the samples from the API reference.

For every endpoint and field, see the [API reference](https://www.tincomply.com/help-center/api).
