# Validation and viewport evidence

Read this reference before declaring a Fusion model complete or publishing screenshots.

## Validation ladder

Validate from contracts outward:

1. **Hierarchy:** expected components exist once, important bodies belong to the correct component, and names are stable.
2. **Dimensions:** measure final body bounding boxes, diameters, lengths, across-flat values, offsets, and hole sizes rather than trusting input constants.
3. **Interfaces:** confirm mating axes, center distances, mounting patterns, and envelope constraints.
4. **Interference:** use Fusion's solid interference analysis for pairs that should clear. Separate intentional same-component overlap from forbidden cross-component collisions.
5. **Clearance:** check each moving component against fixed housing and fasteners, not only gear-to-gear pairs.
6. **Analyses:** create a named section analysis when internals matter and confirm it exists in the final design.
7. **Visual evidence:** inspect screenshots for clipping, missing bodies, accidental visibility state, wrong camera, and misleading occlusion.

A compact validator should print one `PASS` or `FAIL` line per observable criterion and a final result. A captured log is evidence only if rerun against the final script revision.

## Interference discipline

Target checks narrowly. Whole-assembly interference reports contain intentional contacts and rigid compound-body overlap that can hide the actual failure.

Useful groups include:

- each intended mating pair
- every moving component against the fixed housing
- output shaft against bearing and mounting geometry
- repeated fasteners against moving parts

Report result count and volume. Zero volume is the contract where clearance is required.

## Screenshot set

Choose views because they prove something:

- **Hero:** complete assembly, readable scale and materials
- **Detail:** the densest or most distinctive feature
- **Section:** bores, wall thicknesses, shafts, and internal alignment
- **Hidden-component:** internals in their assembled positions with an occluding component hidden
- **Isolated component:** ownership and construction of one meaningful subsystem

Do not create many near-duplicate angles. Three to six distinct views are usually stronger than a large gallery.

## Deterministic camera

Set camera type, eye, target, up vector, and view extents explicitly. Clear selections and refresh before capture:

```python
vp = app.activeViewport
cam = vp.camera
cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
cam.eye = adsk.core.Point3D.create(5.5, -7.0, -3.2)
cam.target = adsk.core.Point3D.create(0, 0, 1.0)
cam.upVector = adsk.core.Vector3D.create(0.65, 0.76, 0)
cam.viewExtents = 3.8
cam.isFitView = False
vp.camera = cam
ui.activeSelections.clear()
vp.refresh()
```

After changing visibility or section state, allow Fusion to redraw before requesting the screenshot. If a capture is black or stale, refresh and retry once rather than publishing it.

## Visibility views

Before each capture, establish a known baseline by enabling all intended occurrences and bodies and disabling unrelated analyses. Then hide only the named components or bodies needed for that view.

Do not move parts merely to fake an exploded view unless the task explicitly requests one. Hidden-component images should preserve true assembled positions.

After the last capture:

- restore all intended occurrence and body visibility
- turn off temporary section analyses
- clear selections
- restore the useful hero camera
- refresh the viewport

## Final evidence record

Record:

- what each image demonstrates
- exact image paths and dimensions
- validation script or commands used
- the final PASS/FAIL output
- source facts, derived values, and reconstructed assumptions
- any checks that remain visual-only or were skipped
