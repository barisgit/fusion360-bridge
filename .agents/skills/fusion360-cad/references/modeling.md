# Modeling through FusionBridge

Read this reference before creating or changing live Fusion geometry.

## Reconnaissance

Start with `fusion_health`. Then use a short read-only `fusion_execute_python` script to establish the active state:

```python
design = adsk.fusion.Design.cast(app.activeProduct)
if not design:
    raise RuntimeError("The active product is not a Fusion design")

root = design.rootComponent
print("document:", app.activeDocument.name)
print("design type:", design.designType)
print("occurrences:", root.occurrences.count)
print("root bodies:", root.bRepBodies.count)
print("parameters:", design.userParameters.count)
```

Inspect named occurrences and bodies before mutating an existing design. If destructive edits would affect unrelated or unsaved work, stop and ask.

## Units and parameters

Fusion's low-level geometry constructors use centimeters. Keep conversions obvious:

```python
def cm(mm):
    return mm / 10.0
```

Use named user parameters for dimensions that define the external contract or need later editing. Do not create parameters for every incidental cosmetic number.

For source-grounded work, maintain three categories:

- **Published:** directly dimensioned or stated by the source
- **Derived:** mathematically computed from published values
- **Reconstructed:** inferred from photographs, fit, or engineering judgment

Never let reconstructed internals read as manufacturing truth.

## Components and bodies

Use a component when a part is independently meaningful, selectable, replaceable, or movable. Use multiple bodies inside one component when those bodies are rigidly owned together.

Good assembly ownership:

```text
Root
├── Housing component
│   ├── shell body
│   └── fastener body
├── Input rotor component
└── Output shaft component
```

Avoid placing the whole assembly as unrelated root bodies. Also avoid creating a component per cosmetic detail.

Create sketches, features, and bodies through the owning component. Name every important result immediately; generated defaults make later inspection and validation brittle.

## Assembly-context cuts

A cut created while other occurrences are visible can affect more bodies than intended. Explicitly scope participant bodies:

```python
cut_input = extrudes.createInput(profile, adsk.fusion.FeatureOperations.CutFeatureOperation)
cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(distance_cm))
cut_input.participantBodies = [housing_body]
cut = extrudes.add(cut_input)
```

After holes, bores, pockets, or slots, re-measure neighboring moving parts. A successful feature does not prove the correct body was cut.

## Modeling strategy

- Build external envelopes and interfaces first.
- Validate one representative repeated feature before generating the full set.
- Keep source dimensions and reconstructed coordinates in a compact table near the top of a reproducible script.
- Prefer deterministic geometry over dependence on viewport selection state.
- Use helper functions for repeated stable primitives, not to hide ownership or important feature decisions.
- Print a concise final summary: document name, components, bodies, parameters, and analyses created.

## Materials and appearances

Appearance-library names can vary by Fusion installation. Search available libraries and fail clearly or use a documented fallback. Apply appearances according to physical grouping, not merely to make every component a different color.

## Iteration

A productive loop is:

1. execute one coherent slice
2. inspect stdout and named design entities
3. capture a quick view when shape matters
4. measure the changed interface
5. continue or rebuild from the deterministic script

When repeated patching makes the live document diverge from the reproducible script, rebuild from the script and validate the fresh result.
