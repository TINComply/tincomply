# OpenAPI description

[`openapi.json`](openapi.json) describes the TIN Comply API in OpenAPI 3.0: every endpoint, request field and response field. It mirrors the published [API reference](https://www.tincomply.com/help-center/api); the live copy is at https://www.tincomply.com/help-center/api/openapi.json.

## What to use it for

- **Postman or Insomnia:** import the file to get every request ready to send. A ready-made collection is in the [TIN Comply API workspace on Postman](https://www.postman.com/tincomply-api/tin-comply-api/overview), and as a [file](https://www.tincomply.com/help-center/api/tin-comply-api.postman_collection.json).
- **A client in another language:** feed it to a generator such as OpenAPI Generator.
- **AI coding tools:** give the file to your assistant so it knows the exact fields.
- **Contract tests:** validate your stored responses against the schemas.

## Basics

| | |
|---|---|
| Base URL | `https://www.tincomply.com/api/v1` |
| Authentication | `X-API-Key` header |
| Format | JSON requests and responses |
