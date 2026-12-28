# Contributing

Bug reports and pull requests are welcome.

## Running the tests

The unit tests use a local stub server and never call the real API, so no key is needed.

```sh
# Python
cd python && python -m unittest discover -s tests

# JavaScript (Node 18 or later)
cd js && npm test

# .NET
cd csharp && dotnet test tests/TinComply.Tests

# Java (11 or later, with Maven)
cd java && mvn test

# Go
cd go && go test ./...

# PHP (8.1 or later), from the repository root
php php/tests/run.php
```

## Ground rules

- Use made-up names and the sample identifiers from the API docs in tests and examples. Never a real person's TIN.
- Never commit an API key.
- The libraries stay in step: a change to one usually needs the same change in the others,
  plus a line in `CHANGELOG.md`.
- The libraries cover the endpoints in `openapi/openapi.json`, which mirrors the published API reference.
