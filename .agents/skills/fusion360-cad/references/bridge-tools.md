# FusionBridge tools

Read this reference when exact tool behavior or call ordering matters.

## `fusion_health`

Use first. It checks the localhost add-in connection and returns the running Fusion version and active document name. A healthy result does not prove the active document is the intended design, so inspect it before editing.

## `fusion_execute_python`

Runs Python inside Fusion on its main thread with these globals preloaded:

- `adsk` — `adsk.core` and `adsk.fusion`
- `app` — `adsk.core.Application.get()`
- `ui` — `app.userInterface`

Pass the complete source as the `script` string and use `print()` for compact evidence. The result is JSON containing `ok`, captured `stdout`, and, on failure, `error`.

The add-in waits up to 120 seconds and the MCP adapter up to 130 seconds. Split work into coherent slices rather than relying on one very long execution.

## `fusion_api_docs`

Searches classes installed with the running Fusion version across `adsk.core`, `adsk.fusion`, and `adsk.cam` when available.

- `query` performs a case-insensitive class-name search.
- `member` optionally filters methods and properties.

Use it before guessing an unfamiliar API member. Treat the returned introspection as installed-version evidence, but verify behavior with a minimal live call when feature ownership or assembly context matters.

## `fusion_screenshot`

Returns a PNG of the active viewport. Width and height default to the current viewport when set to `0`; supply both for deterministic published evidence.

Set camera, visibility, selection, and analysis state through `fusion_execute_python`, refresh the viewport, then capture. After several state changes, allow Fusion to redraw before requesting the image.

## Recommended call order

```text
fusion_health
    ↓
fusion_execute_python  inspect active design
    ↓
fusion_api_docs        only for uncertain APIs
    ↓
fusion_execute_python  model one coherent slice
    ↓
fusion_execute_python  validate final geometry
    ↓
fusion_execute_python  set evidence view
    ↓
fusion_screenshot
    ↓
fusion_execute_python  restore visibility and hero view
```

## Failure handling

- Connection failure: confirm Fusion is running and the FusionBridge add-in is enabled.
- Script error: read the returned traceback, inspect current design state, and make the smallest corrective call.
- Timeout: split the script; first determine whether Fusion completed any part of it.
- Black or stale image: refresh, wait for redraw, and retry once.
- Wrong active document: stop before mutation and identify the intended document with the user.
