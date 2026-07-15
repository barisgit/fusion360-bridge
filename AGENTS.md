# AGENTS.md

## Project

Fusion 360 Bridge connects MCP clients to Autodesk Fusion 360 through a stdio Python server and an authenticated localhost add-in.

## Source map

- `addin/FusionBridge/FusionBridge.py` — Fusion add-in, HTTP API, authentication, main-thread dispatch
- `addin/FusionBridge/FusionBridge.manifest` — Fusion add-in metadata and startup behavior
- `src/fusion360_bridge/server.py` — four MCP tools and HTTP forwarding
- `src/fusion360_bridge/cli.py` — `serve`, `install-addin`, and `health` commands
- `pyproject.toml` — package metadata and bundled add-in configuration
- `docs/` — user, reference, and development documentation
- `examples/` — polished, reproducible examples and their viewport evidence
- `research/` — ignored local scratch space; promote durable artifacts into `examples/` or `docs/`
- `.agents/skills/fusion360-cad/` — project skill for operating on live Fusion designs

## Non-negotiable invariants

- Keep the HTTP server bound to `127.0.0.1`.
- Require bearer authentication on every endpoint.
- Never log, return, or commit the bearer token.
- Run all Fusion API work on Fusion's main thread through `adsk.core.CustomEvent`.
- Do not add third-party dependencies to the add-in; it runs in Fusion's embedded Python.
- Preserve the add-in's wheel bundle path in `pyproject.toml`.
- Treat `fusion_execute_python` as arbitrary code execution and document security implications clearly.

## Development workflow

1. Read `docs/development.md` before changing runtime behavior.
2. Make the smallest change that preserves the two-part architecture.
3. Restart the Fusion add-in after add-in changes; restart the MCP process after server changes.
4. Run the repository checks:

```bash
uv run python -m compileall -q src addin
uv run fusion360-bridge --help
uv build
```

5. For runtime behavior, verify the affected tool against a running Fusion instance. There is currently no automated test suite.

## Documentation

- Keep `README.md` short and product-focused.
- Put installation and troubleshooting in `docs/getting-started.md`.
- Put exact tool, endpoint, timeout, and security behavior in `docs/reference.md`.
- Put contributor workflow and architecture constraints in `docs/development.md`.
- Update examples and the pinned release tag when behavior or version changes.
- Use real screenshots and outputs; do not add mock capability claims.

## Releases

Releases are created automatically from `main` when `project.version` in `pyproject.toml` names a tag that does not exist. Never reuse a released version.
