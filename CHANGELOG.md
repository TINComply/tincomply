# Changelog

Changes to the examples, recipes and OpenAPI description in this repository.
Each library keeps its own changelog in its own repository.

## December 2026

- This repository was renamed from `tincomply` to `tincomply-api-examples`. It holds the examples, the recipes and the OpenAPI description.
- Each library moved to its own repository: tincomply-python, tincomply-node, tincomply-dotnet, tincomply-java, tincomply-go and tincomply-php.
- Go, Java and PHP gained a library version of the basic example, next to the one that calls the API directly.
- The Go module path is now `github.com/TINComply/tincomply-go`. The old path `github.com/TINComply/tincomply/go` stays at v0.1.1.

## Earlier history

The entries below are from when the libraries lived in this repository.

## 0.1.1

- Go module `github.com/TINComply/tincomply/go` and PHP package `tincomply/tincomply`.
- Java library `com.tincomply:tincomply` on Maven Central.
- README: what teams use the API for, and connecting AI assistants through the MCP server.
- Recipes: vendor onboarding, checking a CSV of vendors, results that are not ready, and a server endpoint.
- Issue and pull request templates, a code of conduct and an OpenAPI guide.
- The publish workflow skips versions that are already on a registry.
- Package descriptions and keywords reworded for registry search.

## 0.1.0

First release.

- Python package `tincomply`, JavaScript package `tincomply` and .NET package `TinComply`.
- All eleven validation services, multi-service `validate`, `request-details`, `reveal-ein`, `history` and service status.
- Helpers for results that are not ready yet: pending services, completion check and wait.
- `tincomply` command-line tool in the Python and JavaScript packages.
- Examples in cURL, Python, JavaScript, C#, Go, Java, PHP, Ruby, Rust and PowerShell.
