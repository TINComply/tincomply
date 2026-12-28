# Contributing

Bug reports and pull requests are welcome.

## Where things live

Each library has its own repository, with its own tests and issue tracker:
[Python](https://github.com/TINComply/tincomply-python), [JavaScript](https://github.com/TINComply/tincomply-node), [.NET](https://github.com/TINComply/tincomply-dotnet), [Java](https://github.com/TINComply/tincomply-java), [Go](https://github.com/TINComply/tincomply-go) and [PHP](https://github.com/TINComply/tincomply-php).
This repository holds the examples, the recipes and the OpenAPI description. Each library's README says how to run its tests.

## Ground rules

- Use made-up names and the sample identifiers from the API docs in tests and examples. Never a real person's TIN.
- Never commit an API key.
- The libraries stay in step: a change to one usually needs the same change in the others,
  plus a line in each `CHANGELOG.md`.
- The libraries cover the endpoints in `openapi/openapi.json`, which mirrors the published API reference.
