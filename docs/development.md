# Development

## Repository layout

```text
addin/FusionBridge/          Fusion add-in and manifest
src/fusion360_bridge/        CLI and stdio MCP adapter
.github/workflows/           release automation
README.md                    product overview and quick start
docs/                        focused user and contributor guides
examples/                    polished examples and viewport evidence
research/                    ignored local experiment scratch space
.agents/skills/              project-local agent workflows
```

The system has two deliberately small parts:

- The **Fusion add-in** owns the authenticated HTTP server and marshals work to Fusion's main thread.
- The **MCP adapter** owns the four stdio tools and forwards requests to localhost HTTP.

Keep that boundary simple. The add-in must use only modules available in Fusion's embedded Python; package dependencies belong in the MCP adapter.

## Local setup

Install dependencies:

```bash
uv sync
```

For active add-in development on macOS, symlink the checkout so Fusion loads edits directly:

```bash
ADDINS="$HOME/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns"
mkdir -p "$ADDINS"
ln -s "$(pwd)/addin/FusionBridge" "$ADDINS/FusionBridge"
```

If `FusionBridge` already exists there, move or remove it first. The installer intentionally refuses to replace a development symlink.

On Windows, the add-in directory is:

```text
%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\FusionBridge
```

A directory junction or an explicit `install-addin` copy can be used for local development.

## Run the local MCP server

Point the MCP client at the checkout:

```json
{
  "mcpServers": {
    "fusion360": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/absolute/path/to/fusion360-bridge",
        "fusion360-bridge",
        "serve"
      ]
    }
  }
}
```

Restart the add-in after changing `addin/FusionBridge/FusionBridge.py`. Restart the MCP process after changing `src/fusion360_bridge/`.

## Checks

There is not yet an automated test suite. Before committing, run:

```bash
uv run python -m compileall -q src addin
uv run fusion360-bridge --help
uv build
```

For behavior changes, also verify against a running Fusion instance:

1. `fusion360-bridge health` reports the active document.
2. The affected MCP tool returns the expected result.
3. Fusion remains responsive while the request runs.
4. Authentication failures and script errors remain structured responses.

## Architecture invariants

Preserve these constraints:

- Bind the add-in server to `127.0.0.1`, never all interfaces.
- Authenticate every endpoint before dispatching work.
- Run every Fusion API operation on the main thread through the custom event queue.
- Keep the token out of logs, responses, source control, and MCP tool output.
- Keep MCP tool descriptions concrete enough for an agent to call correctly.
- Keep the bundled add-in path in `pyproject.toml` working for wheel builds.

## Adding a tool or endpoint

Prefer extending an existing general interface before adding a narrow action. `fusion_execute_python` is intentionally the universal escape hatch.

When a new endpoint is justified:

1. Add dispatch and response handling in `addin/FusionBridge/FusionBridge.py`.
2. Keep Fusion API work inside `_ExecuteHandler.notify` on the main thread.
3. Add the MCP wrapper in `src/fusion360_bridge/server.py` if agents need it.
4. Document inputs, outputs, errors, timeouts, and security implications in [reference.md](reference.md).
5. Verify the source checkout and the built wheel.

## Releases

Releases are automated from `main`:

1. Update `project.version` in `pyproject.toml`.
2. Push the release commit to `main`.
3. `.github/workflows/release.yml` builds and smoke-tests the wheel.
4. If the version tag does not exist, CI creates the tag and GitHub release.

Use a new version for every releasable change. An existing release is never overwritten.

## Follow-up work

Runtime and documentation issues found during dogfooding are tracked in [backlog.md](backlog.md).
