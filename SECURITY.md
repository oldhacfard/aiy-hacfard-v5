# Security boundary notes

- This web service is designed for localhost use only (Compose binds ports to 127.0.0.1).
- Provider credentials are environment configuration. Never place secrets in frontend JavaScript or commit .env.
- File operations are limited to a resolved workspace root and text files <= 2 MB per operation.
- The initial terminal and arbitrary code execution features are deliberately absent.
- Do not expose the service publicly without authentication, HTTPS, CSRF protections, rate limits, and a reviewed threat model.
- The provider may retain prompts according to its own policy; avoid sending sensitive data unless you have reviewed the provider.
- Workspace deletion has no recycle-bin yet. Treat file deletion as permanent.
