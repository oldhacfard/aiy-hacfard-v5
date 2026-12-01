# Full Autonomous AI Platform — Roadmap

## Phase 1 — Working foundation (started)
- [x] Provider-backed chat endpoint and clear unconfigured-provider error
- [x] Modes with separate system behavior policies
- [x] Workspace file API with traversal protection and size limits
- [x] Docker Compose deployment; localhost-bound ports and container hardening
- [x] Responsive chat interface and persisted local history
- [ ] Run tests and smoke-test Docker build in a CI runner

## Phase 2 — Streaming, provider UX, prompt settings
- [ ] Frontend streaming (SSE)
- [ ] Provider/model settings UI with encrypted-at-rest secret strategy
- [ ] Conversation export/import and markdown rendering

## Phase 3 — Local model runtime
- [ ] llama.cpp/GGUF engine adapter, model catalogue and resumable downloads
- [ ] Hardware detection, quantization guide, load/unload and progress
- [ ] Benchmarks on supported hardware; no inflated capability claims

## Phase 4 — Web retrieval & MCP
- [ ] Search and page fetch with citations and source extraction
- [ ] MCP client transports, tool/resource/prompt discovery, user approval UI
- [ ] Tool-call loop, quotas, audit logs and cancellation

## Phase 5 — Coding agent & sandbox
- [ ] File tree, editor, diffs, backup/undo, project inspection
- [ ] Container sandbox for code execution; no host shell or credential access
- [ ] Test execution and bounded retry loop with report

## Phase 6 — Memory, project spaces, Android
- [ ] Opt-in project memory with inspect/edit/delete controls
- [ ] PWA install flow and Android testing
- [ ] Accessibility, responsive polish, security review

## Size goal
The requested ~50 GB is an upper budget, not a single model size promise. Model files will be optional and selected by hardware; quality, RAM/VRAM, and storage trade-offs will be measured and documented.
