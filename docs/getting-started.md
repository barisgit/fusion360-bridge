# Getting started

This guide connects an MCP-capable AI client to a running Autodesk Fusion 360 instance.

## Requirements

- Autodesk Fusion 360 on macOS or Windows
- An MCP-capable client
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)

No separate daemon or global Python package is required. The MCP client launches the bridge with `uvx` when needed.

## Configure your MCP client

Add the server under your client's `mcpServers` configuration. The exact location of that configuration depends on the client.

```json
{
  "mcpServers": {
    "fusion360": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/barisgit/fusion360-bridge@v0.3.1",
        "fusion360-bridge",
        "serve"
      ]
    }
  }
}
```

Use a release tag rather than `main` for a reproducible installation.

## Start the add-in

The first `serve` launch copies the bundled add-in into Fusion's standard AddIns directory if it is not already present.

1. Launch your MCP client once so it starts the server.
2. Restart Fusion 360.
3. If the add-in did not start automatically, open **Utilities → Add-Ins** (`Shift+S`), select **FusionBridge**, enable **Run on Startup**, and click **Run**.

The add-in creates a random bearer token on first run at:

```text
~/.local/state/fusion-bridge/secret
```

If `XDG_STATE_HOME` is set, the file is stored at `$XDG_STATE_HOME/fusion-bridge/secret` instead.

## Verify the connection

Ask the MCP client to call `fusion_health`, or run:

```bash
uvx --from git+https://github.com/barisgit/fusion360-bridge@v0.3.1 \
  fusion360-bridge health
```

A healthy bridge returns JSON similar to:

```json
{"ok": true, "fusion_version": "2.0.XXXXX", "document": "Bracket v3"}
```

## Install the add-in explicitly

Normally this is unnecessary. To copy or replace it yourself:

```bash
uvx --from git+https://github.com/barisgit/fusion360-bridge@v0.3.1 \
  fusion360-bridge install-addin
```

Restart Fusion after replacing the add-in.

## Update

Change the pinned tag in your MCP configuration. Because `uvx` caches builds and an existing add-in is not overwritten automatically, also replace the add-in explicitly:

```bash
uvx --refresh \
  --from git+https://github.com/barisgit/fusion360-bridge@v0.3.1 \
  fusion360-bridge install-addin
```

Use the new tag in both places, then restart Fusion.

## Troubleshooting

### `Could not reach FusionBridge`

Fusion is closed or the add-in is not running. In Fusion, open **Utilities → Add-Ins** (`Shift+S`) and run **FusionBridge**.

### `No secret` or `secret not found`

Run the add-in inside Fusion once. It creates the secret file during startup.

### The MCP tools do not appear

Restart the MCP client after changing its configuration. Check that `uvx` is available in the environment used to launch the client.

### The server works, but behavior looks outdated

`serve` does not overwrite an existing add-in. Run `install-addin` with the desired release, restart Fusion, and try again.

### Port `7654` is already in use

Stop any stale FusionBridge instance. Only one add-in server can bind to `127.0.0.1:7654` at a time.

## Next steps

- See the [tool and HTTP reference](reference.md).
- Try the prompts in the [README](../README.md#try-it).
- For a source checkout, follow the [development guide](development.md).
