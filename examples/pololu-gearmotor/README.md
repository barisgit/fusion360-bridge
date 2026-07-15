# Pololu micro metal gearmotor

This experiment started with a blank Fusion 360 document and the public documentation for [Pololu item #2202](https://www.pololu.com/product/2202). Fusion 360 Bridge created a seven-component, 33-body assembly, assigned material appearances, saved a longitudinal section analysis, and validated the result inside Fusion.

![Complete Pololu micro metal gearmotor assembly in Fusion 360](images/pololu-gearmotor.png)

## What it demonstrates

- Building a structured assembly rather than a single decorative body
- Translating published dimensions into named Fusion parameters
- Reconstructing a four-stage gear train from published tooth counts
- Assigning brass, steel, plastic, copper, and black-chrome appearances
- Creating detailed repeated geometry and a D-shaped output shaft
- Saving a section analysis for internal inspection
- Measuring geometry and checking solid interference at runtime
- Capturing deterministic viewport evidence through the bridge

## Result

| Property | Result |
| --- | --- |
| Assembly hierarchy | 7 independently meaningful components |
| Geometry | 33 named bodies |
| Published parameters | 8 |
| Gear train | 16/31, 14/33, 13/35, 14/34 teeth |
| Exact ratio | 29.8609:1 |
| Validation | Passed |

| Gearbox detail | Longitudinal section |
| --- | --- |
| ![Close view of the four-stage brass and steel gear train](images/pololu-gearmotor-gearbox.png) | ![Fusion longitudinal section through the motor and gearbox](images/pololu-gearmotor-section.png) |

## Hidden-component views

These captures use Fusion's component and body visibility controls to expose the assembly structure without moving any geometry.

| Housing hidden | Moving drivetrain only |
| --- | --- |
| ![Motor and four-stage drivetrain with the gearbox housing component hidden](images/pololu-gearmotor-without-housing.png) | ![Input rotor, compound gears, and output assembly with the motor and housing hidden](images/pololu-gearmotor-drivetrain.png) |

| Gearbox opened | Housing component only |
| --- | --- |
| ![Gearmotor with the front and middle gearbox plates hidden to reveal the gear train](images/pololu-gearmotor-open-gearbox.png) | ![Brass gearbox plates, spacers, bearing boss, mounting holes, and retaining screws with all other components hidden](images/pololu-gearmotor-housing.png) |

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

The public drawing does not dimension the proprietary internal gear module, shaft coordinates, plate thicknesses, or spacer positions. Those features are explicitly illustrative reconstructions, not production CAD.

## Reproduce it

With Fusion open and FusionBridge running:

1. Call `fusion_execute_python` with the contents of [`build.py`](build.py). This creates a fresh document and the complete assembly.
2. Call `fusion_execute_python` with [`validate.py`](validate.py).
3. Compare the output with the captured [`validation.txt`](validation.txt).

The validation checks component structure, key dimensions, the published ratio, every gear-pair spacing, solid gear interference, rotating-part clearance from the housing, and the saved section analysis.

## Files

- [`build.py`](build.py) — reproducible assembly generator
- [`validate.py`](validate.py) — runtime dimensional and interference checks
- [`validation.txt`](validation.txt) — captured passing output from the final model
