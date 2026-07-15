# Tool and HTTP reference

Fusion 360 Bridge has two interfaces:

1. Four MCP tools for AI clients
2. A small authenticated HTTP API for scripts and integrations

Both interfaces reach the same add-in running inside Fusion 360.

## MCP tools

### `fusion_health`

Checks connectivity and returns the Fusion version and active document name.

```json
{"ok": true, "fusion_version": "2.0.XXXXX", "document": "Bracket v3"}
```

### `fusion_execute_python`

Runs Python inside Fusion on its main thread.

| Input | Type | Description |
| --- | --- | --- |
| `script` | string | Python source to execute |

The execution environment preloads:

- `adsk` — `adsk.core` and `adsk.fusion`
- `app` — `adsk.core.Application.get()`
- `ui` — `app.userInterface`

Use `print()` for output. Standard output and standard error are captured together.

```python
design = app.activeProduct
root = design.rootComponent
print(root.name)
print(root.bRepBodies.count)
```

Success:

```json
{"ok": true, "stdout": "Root Component\n2\n"}
```

Failure:

```json
{"ok": false, "stdout": "", "error": "Traceback ..."}
```

The request timeout is 120 seconds in the add-in and 130 seconds in the MCP adapter.

### `fusion_api_docs`

Searches the API installed with the running Fusion version. This uses Python introspection; it does not need internet access.

| Input | Type | Required | Description |
| --- | --- | --- | --- |
| `query` | string | yes | Case-insensitive class-name search |
| `member` | string | no | Filter methods and properties by name |

Examples:

```text
query:  ExtrudeFeatures
member: createInput
```

The search covers `adsk.core`, `adsk.fusion`, and `adsk.cam` when the CAM module is available. It returns up to eight matching classes.

### `fusion_screenshot`

Captures the active viewport as a PNG.

| Input | Type | Default | Description |
| --- | --- | --- | --- |
| `width` | integer | `0` | Output width; `0` keeps the viewport width |
| `height` | integer | `0` | Output height; `0` keeps the viewport height |

## MCP skill resources

The server ships a progressive-disclosure workflow alongside its tools using the resource-based [draft MCP Skills Extension](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2640).

| Resource URI | Content |
| --- | --- |
| `skill://index.json` | Agent Skills discovery index |
| `skill://fusion360-cad/SKILL.md` | Inspect, model, validate, and evidence workflow |
| `skill://fusion360-cad/references/bridge-tools.md` | Exact tool sequencing and failure handling |
| `skill://fusion360-cad/references/modeling.md` | Units, hierarchy, feature ownership, and cut scoping |
| `skill://fusion360-cad/references/validation-and-evidence.md` | Measurements, interference checks, sections, and screenshots |

Compatible hosts can discover the skill through `resources/list` and load its files through `resources/read`. The server instructions also point directly to the root skill URI, so clients without index integration can still load it explicitly. The skill remains available as a project-local file under `.agents/skills/` for hosts that discover filesystem skills.

## HTTP API

The add-in listens only on:

```text
http://127.0.0.1:7654
```

Every request requires the bearer token created by the add-in:

```bash
TOKEN=$(cat "${XDG_STATE_HOME:-$HOME/.local/state}/fusion-bridge/secret")
```

### Health

```bash
curl -s \
  -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:7654/health
```

### Execute Python

```bash
curl -s \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -X POST http://127.0.0.1:7654/execute \
  -d '{"script":"print(app.version)"}'
```

### Search API docs

```bash
curl -sG \
  -H "Authorization: Bearer $TOKEN" \
  --data-urlencode "q=ExtrudeFeatures" \
  --data-urlencode "member=createInput" \
  http://127.0.0.1:7654/docs
```

### Capture a screenshot

```bash
curl -s \
  -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:7654/screenshot?width=1600&height=900" \
  -o fusion.png
```

## Endpoint summary

| Method | Path | Result |
| --- | --- | --- |
| `GET` | `/health` | Fusion version and active document |
| `POST` | `/execute` | Captured script result as JSON |
| `GET` | `/docs?q=...&member=...` | Installed API matches as JSON |
| `GET` | `/screenshot?width=...&height=...` | PNG image |

Unknown routes return `404`; missing or incorrect credentials return `401`.

## CLI

| Command | Description |
| --- | --- |
| `fusion360-bridge serve` | Run the stdio MCP server; also the default command |
| `fusion360-bridge install-addin` | Copy or replace the bundled Fusion add-in |
| `fusion360-bridge health` | Check the running add-in directly |

## Architecture and thread safety

The HTTP listener runs on a background thread, but Fusion's API is not thread-safe. Every health check, script, docs lookup, and screenshot request is queued and sent to Fusion's main thread through `adsk.core.CustomEvent`. The HTTP request waits for that main-thread work to finish.

## Security model

`/execute` is deliberately powerful: it executes arbitrary Python in Fusion's process with the permissions of the current user.

The bridge protects that interface by:

- binding only to `127.0.0.1`
- requiring a random 256-bit bearer token
- creating the token directory with mode `0700`
- creating the token file with mode `0600`

Do not expose port `7654`, forward it to another machine, commit the token, or disable authentication. Only connect clients and agents you trust.
