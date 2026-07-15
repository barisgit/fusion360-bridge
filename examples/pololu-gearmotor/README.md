# Pololu micro metal gearmotor

This experiment started with a blank Fusion 360 document and the public documentation for [Pololu item #2202](https://www.pololu.com/product/2202). Fusion 360 Bridge created a seven-component, 34-body assembly, assigned material appearances, saved a longitudinal section analysis, and validated the result inside Fusion.

![Complete Pololu micro metal gearmotor assembly in Fusion 360](images/pololu-gearmotor.png)

## What it demonstrates

- Building a structured assembly rather than a single decorative body
- Translating published dimensions into named Fusion parameters
- Reconstructing a four-stage gear train from published tooth counts
- Giving every compound shaft a plate-supported bearing span
- Modeling a hollow motor can around a continuous shaft and simplified rotor
- Terminating the diagonal tie-spacer sleeves at each gearbox plate
- Assigning brass, steel, plastic, copper, and black-chrome appearances
- Creating detailed repeated geometry and a D-shaped output shaft
- Saving a section analysis for internal inspection
- Measuring tooth, bearing, and housing clearances at runtime
- Checking all 21 cross-component pairs plus same-component spacer/plate contact
- Capturing deterministic viewport evidence through the bridge

## Result

| Property | Result |
| --- | --- |
| Assembly hierarchy | 7 independently meaningful components |
| Geometry | 34 named bodies |
| Published parameters | 8 |
| Gear train | 16/31, 14/33, 13/35, 14/34 teeth |
| Exact ratio | 29.8609:1 |
| Validation | Passed |

| Gearbox detail | Longitudinal axial section |
| --- | --- |
| ![Close view of the four-stage brass and steel gear train](images/pololu-gearmotor-gearbox.png) | ![Fusion longitudinal section exposing the hollow motor can, continuous rotor, plate stack, and output axis; off-axis compound gears are hidden for clarity](images/pololu-gearmotor-section.png) |

The section capture uses the saved center analysis but hides the three off-axis compound-gear components. This removes misleading tangential tooth slivers while preserving every component in the model and leaving the analysis itself unchanged.

## Hidden-component views

These captures use Fusion's component and body visibility controls to expose the assembly structure without moving any geometry.

| Housing hidden | Moving drivetrain only |
| --- | --- |
| ![Motor and four-stage drivetrain with the gearbox housing component hidden](images/pololu-gearmotor-without-housing.png) | ![Continuous input rotor, compound gears, and output assembly with the motor and housing hidden](images/pololu-gearmotor-drivetrain.png) |

| Gearbox opened | Housing component only |
| --- | --- |
| ![Gearmotor with the front and middle gearbox plates hidden to reveal the supported gear train](images/pololu-gearmotor-open-gearbox.png) | ![Brass gearbox plates, spacers, bearing boss, mounting holes, shaft bores, and retaining screws with all other components hidden](images/pololu-gearmotor-housing.png) |

## Ground truth and reconstruction

The external envelope and interfaces follow Pololu's [April 2024 dimensioned drawing](https://www.pololu.com/file/0J949/micro-metal-gearmotor-dimensions.pdf):

- 12 × 10 × 9 mm gearbox envelope
- 15 mm motor-can length
- 3 mm diameter, 2.5 mm across-flat, 9 mm output shaft
- 1 mm diameter, 4.5 mm item-specific rear shaft
- Two M1.6 mounting holes

Pololu also publishes the exact reduction:

```text
(31 × 33 × 35 × 34) / (16 × 14 × 13 × 14) = 29.86:1
```

The public drawing does not dimension the proprietary internal gear module, shaft coordinates, plate thicknesses, bearing bores, rotor geometry, or spacer positions. Those features are explicitly illustrative engineering reconstructions, not production CAD.

## Reproduce it

With Fusion open and FusionBridge running:

1. Call `fusion_execute_python` with the contents of [`build.py`](build.py). This creates a fresh document and the complete assembly.
2. Call `fusion_execute_python` with [`validate.py`](validate.py).
3. Compare the output with the captured [`validation.txt`](validation.txt).

The validation checks component ownership and placement, the published dimensions and ratio, full axial overlap and positive tooth clearance at every mesh, measured radial clearance at every reconstructed bearing, plate-terminated tie-spacer sleeves, all cross-component interference pairs, the saved section analysis, and the restored hero-view state.

## Files

- [`build.py`](build.py) — reproducible assembly generator
- [`validate.py`](validate.py) — runtime dimensional, clearance, and interference checks
- [`validation.txt`](validation.txt) — captured passing output from the final model
