# Known gaps and follow-up work

This is the working list of concrete issues found while documenting and dogfooding the bridge. Keep speculative features out; add an item only when there is evidence from code or runtime use.

## High priority

- [ ] **Make `fusion_api_docs` match its description.** The MCP description promises signatures, but `_api_docs` currently returns names and truncated docstrings only. Either return real signatures or remove the claim. (`src/fusion360_bridge/server.py`, `addin/FusionBridge/FusionBridge.py`)
- [ ] **Detect and replace stale add-ins.** `serve` never overwrites an existing add-in, so changing the pinned package version can leave the MCP adapter and Fusion add-in on different releases. Add bridge/add-in version reporting and a safe update path. (`src/fusion360_bridge/cli.py`)
- [ ] **Make screenshots wait for a completed render.** A capture immediately after geometry or camera changes can return a black or partially rendered frame. Add a reliable refresh/readiness strategy and a regression check. (`addin/FusionBridge/FusionBridge.py`)
- [ ] **Add automated tests.** There is no test suite. Start with CLI installation paths, authentication, HTTP routing, request validation, timeout behavior, and MCP forwarding; isolate Fusion-only integration tests behind an explicit runtime check.

## API and reliability

- [ ] **Improve API-doc search.** Search is limited to class-name substrings, eight results, and 500-character member docs. Add member/full-text search, signatures, type information, explicit result limits, and pagination or continuation.
- [ ] **Return consistent MCP errors.** `fusion_health`, `fusion_execute_python`, and `fusion_api_docs` convert connection failures to text, while `fusion_screenshot` raises. Normalize connection, authentication, HTTP status, timeout, and Fusion-side errors across all four tools. (`src/fusion360_bridge/server.py`)
- [ ] **Expose version information from `/health`.** Report compatible MCP adapter and add-in versions so stale installations are obvious during diagnosis.
- [ ] **Define execution limits.** Document or enforce script payload size, queue behavior, cancellation expectations, and concurrency semantics. Arbitrary execution is intentional, but resource behavior should be predictable.

## Agent experience

- [x] **Create a Fusion 360 agent skill from tested patterns.** `.agents/skills/fusion360-cad/` covers health, inspection, API lookup, execution, units, hierarchy, assembly-context cuts, validation, camera framing, hidden-component evidence, recovery, and source-grounded reconstruction. The MCP server also publishes it through `skill://` resources and a discovery index.
- [ ] **Make evidence-driven review mandatory for showcase CAD.** Before publishing claims, require source-dimension checks, component hierarchy review, interference analysis, a saved section analysis, multiple inspection views, and an independent review pass.
- [ ] **Record Fusion API quirks as they are verified.** Current dogfooding examples include root-component naming restrictions, multi-profile feature behavior, viewport render timing, and appearance-library lookup. Keep these as proven recipes, not generic advice.
- [x] **Replace the initial README images with the final datasheet-grounded showcase.** Added source-colored, fully framed Pololu gearmotor views with published-dimension attribution.

## Project hygiene

- [ ] **Add the license file.** `pyproject.toml` declares MIT, but the repository does not contain a `LICENSE` file.
- [ ] **Add documentation checks to CI.** Validate internal links, code-block commands where practical, packaging, and pinned-version references.

