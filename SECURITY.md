# Security

## Reporting a problem

Email **dev@tincomply.com** with the subject "Security" and what you found and how to reproduce it.
Please do not open a public issue for a security problem. We reply within two business days.

## Keeping your API key safe

- Keep the key in an environment variable (`TINCOMPLY_API_KEY`) or a secrets manager, never in source code.
- Call the API from your server, not from a browser or mobile app, where the key would be visible.
- Give each key only the permissions it needs, and deactivate keys you no longer use
  (Admin > API Key Management in the portal).
- If a key is exposed, deactivate it in the portal and create a new one.

Never include a real TIN, SSN or API key in an issue, pull request or example.
