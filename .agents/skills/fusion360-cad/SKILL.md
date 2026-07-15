---
name: fusion360-cad
description: Use when controlling Fusion 360 through FusionBridge to inspect, create, edit, or validate CAD; manage components, bodies, parameters, materials, and sections; or capture viewport evidence. Skip ordinary bridge source-code or documentation changes that do not operate on a live Fusion design.
compatibility: Requires Autodesk Fusion 360 with the FusionBridge add-in running and its MCP tools available.
---
# Fusion 360 CAD

Build CAD through a live inspect–model–validate–show loop. A plausible screenshot is not proof that geometry, hierarchy, or clearances are correct.

## Route the task

- Read [modeling](references/modeling.md) before creating or changing geometry, assembly structure, parameters, or appearances.
- Read [validation and evidence](references/validation-and-evidence.md) before final review, measurement, interference checking, section analysis, or screenshots.
- Read [FusionBridge tools](references/bridge-tools.md) only when exact tool inputs, outputs, ordering, or timeouts matter.
- Use the [Pololu gearmotor example](https://github.com/barisgit/fusion360-bridge/tree/main/examples/pololu-gearmotor) as the full source-to-model pattern, not as a geometry template.

## Core workflow

1. **Connect and inspect.** Call `fusion_health`, then inspect the active document, design type, root component, occurrences, bodies, parameters, selections, and relevant analyses. Do not assume the user's visible state matches the task.
2. **Define observable success.** Record required geometry, hierarchy, dimensions, interfaces, movement boundaries, materials, and evidence. When recreating a real object, separate published facts from visual estimates and engineering reconstructions.
3. **Choose ownership before geometry.** Make independently meaningful, selectable, or moving parts components. Keep rigid subgeometry as named bodies inside its owning component.
4. **Model in vertical slices.** Execute the smallest coherent script, inspect stdout and the design, then continue. Name components, bodies, parameters, features, and analyses so the design explains itself.
5. **Validate numerically.** Measure final bodies, verify hierarchy and parameters, check intended interfaces, and run targeted solid-interference and clearance checks. Treat visual review as an additional check, never a substitute.
6. **Capture evidence.** Produce a deterministic hero view plus only the detail, section, hidden-component, or isolated-component views that prove the result. Inspect the images yourself.
7. **Restore the workspace.** Re-enable temporarily hidden components and bodies, disable temporary section views, clear selections, and leave a useful camera view. Never close, overwrite, or discard an unsaved user document without explicit approval.

## Invariants

- Prefer the Fusion API over desktop clicking when the API exposes the operation.
- Consult `fusion_api_docs` or installed API introspection instead of guessing unfamiliar members.
- Remember that raw Fusion geometry coordinates are centimeters and angles are radians; convert explicit task dimensions at the boundary.
- Scope assembly-context cut features to their intended participant bodies so they cannot trim neighboring components.
- Preserve component ownership: create sketches and features in the component that owns the resulting geometry.
- Use deterministic scripts and emit concise summaries that make reruns auditable.
- `fusion_execute_python` runs arbitrary Python in Fusion's process. Do not expose secrets, execute untrusted code, or alter unrelated files or documents.

## Completion report

Lead with the result. State:

- what changed in Fusion
- component/body/parameter counts when relevant
- the checks run and their outcomes
- screenshot or artifact paths
- sourced-versus-reconstructed limitations
- any skipped check or remaining risk
