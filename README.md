# AIY Hacfard V5 — Custom AI Platform

An original modular AI workspace foundation for local-first and provider-backed chat, coding tools, MCP integrations, and safe workspace operations.

## Phase 1 foundation
- FastAPI backend with OpenAI-compatible provider configuration
- Chat API with streaming (SSE) and non-streaming support
- Modes: Fast, Thinking, Coding, Agent (prompt policies differ)
- Persistent workspace file APIs with path traversal protections
- Responsive web chat UI with history in browser storage
- Docker Compose deployment

## Quickstart (Docker)
1. Copy `.env.example` to `.env` and configure provider settings if desired.
2. Run `docker compose up --build`.
3. Open http://localhost:8080.

Without a provider configured, the app returns a clear configuration error; it does not fake AI answers.

## Provider configuration
`AI_BASE_URL` (default OpenAI API URL), `AI_API_KEY`, and `AI_MODEL` are environment variables. The provider must expose an OpenAI-compatible `/chat/completions` endpoint.

## Security
- Keep the service bound to localhost by default.
- Never commit API keys.
- Workspace paths are normalized and checked against the workspace root.
- Shell execution is intentionally not part of this initial foundation.

## Development
Run backend tests with `python -m unittest discover -s backend/tests`.

## Roadmap
See `ROADMAP.md`. This is an active build, not a claim that all autonomous features are implemented.
