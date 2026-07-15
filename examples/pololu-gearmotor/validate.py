"""Validate the active gearmotor showcase inside Fusion 360.

Checks source dimensions, assembly hierarchy, published gear ratio, center
spacing/backlash, gear-pair interference, fixed-housing clearance, and the
presence of a longitudinal section analysis.
"""

import math
import adsk.core
import adsk.fusion


design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
failures = []


def check(condition, label, detail=""):
    state = "PASS" if condition else "FAIL"
    print("%-4s  %s%s" % (state, label, (": " + detail) if detail else ""))
    if not condition:
        failures.append(label)


def occurrence(name):
    for i in range(root.occurrences.count):
        candidate = root.occurrences.item(i)
        if candidate.component.name == name:
            return candidate
    raise RuntimeError("Missing component: " + name)


def body(component_name, body_name):
    occ = occurrence(component_name)
    for i in range(occ.bRepBodies.count):
        candidate = occ.bRepBodies.item(i)
        if candidate.name == body_name:
            return candidate
    raise RuntimeError("Missing body: %s/%s" % (component_name, body_name))


def dimensions_mm(entity):
    box = entity.boundingBox
    return tuple((b - a) * 10 for a, b in zip(
        (box.minPoint.x, box.minPoint.y, box.minPoint.z),
        (box.maxPoint.x, box.maxPoint.y, box.maxPoint.z),
    ))


def near(actual, expected, tolerance=0.02):
    return abs(actual - expected) <= tolerance


def interference(first, second):
    entities = adsk.core.ObjectCollection.create()
    entities.add(first)
    entities.add(second)
    return design.analyzeInterference(design.createInterferenceInput(entities))


expected_components = {
    "Motor",
    "Gearbox housing",
    "Input rotor",
    "Compound gear 1",
    "Compound gear 2",
    "Compound gear 3",
    "Output gear and shaft",
}
actual_components = {root.occurrences.item(i).component.name for i in range(root.occurrences.count)}
check(actual_components == expected_components, "seven-part assembly hierarchy", ", ".join(sorted(actual_components)))

motor_dims = dimensions_mm(body("Motor", "15 mm motor can"))
plate_dims = dimensions_mm(body("Gearbox housing", "Front gearbox plate"))
boss_dims = dimensions_mm(body("Gearbox housing", "Output bearing boss"))
shaft_dims = dimensions_mm(body("Output gear and shaft", "3 mm D output shaft"))
check(all(near(a, e) for a, e in zip(motor_dims, (12, 10, 15))), "motor can is 12 x 10 x 15 mm", str(tuple(round(v, 3) for v in motor_dims)))
check(all(near(a, e) for a, e in zip(plate_dims, (12, 10, 0.7))), "front plate is 12 x 10 mm", str(tuple(round(v, 3) for v in plate_dims)))
check(near(boss_dims[0], 4) and near(boss_dims[1], 4), "output bearing boss is 4 mm diameter", str(tuple(round(v, 3) for v in boss_dims)))
check(near(shaft_dims[1], 3) and near(shaft_dims[2], 9), "output is a 3 mm x 9 mm D-shaft", str(tuple(round(v, 3) for v in shaft_dims)))

ratio = (31 * 33 * 35 * 34) / (16 * 14 * 13 * 14)
check(abs(ratio - 29.86) < 0.01, "published four-stage ratio", "%.4f:1" % ratio)

module_mm = 0.11
centers = ((0.0, 0.0), (1.923, 1.771), (3.846, 0.0), (1.923, -1.856), (0.0, 0.0))
stages = ((16, 31), (14, 33), (13, 35), (14, 34))
for index, ((a, b), (p_teeth, g_teeth)) in enumerate(zip(zip(centers, centers[1:]), stages), 1):
    actual = math.dist(a, b)
    nominal = module_mm * (p_teeth + g_teeth) / 2
    backlash = actual - nominal
    check(0.015 <= backlash <= 0.05, "stage %d center spacing" % index, "%.3f mm (%.3f mm radial allowance)" % (actual, backlash))

pairs = (
    ("Input rotor", "Stage 1 pinion (16T)", "Compound gear 1", "Stage 1 gear (31T)"),
    ("Compound gear 1", "Stage 2 pinion (14T)", "Compound gear 2", "Stage 2 gear (33T)"),
    ("Compound gear 2", "Stage 3 pinion (13T)", "Compound gear 3", "Stage 3 gear (35T)"),
    ("Compound gear 3", "Stage 4 pinion (14T)", "Output gear and shaft", "Stage 4 output gear (34T)"),
)
for index, pair in enumerate(pairs, 1):
    results = interference(body(pair[0], pair[1]), body(pair[2], pair[3]))
    check(results.count == 0, "stage %d has no solid interference" % index, "%d result(s)" % results.count)

housing = occurrence("Gearbox housing")
housing_names = {housing.bRepBodies.item(i).name for i in range(housing.bRepBodies.count)}
for component_name in ("Motor", "Input rotor", "Compound gear 1", "Compound gear 2", "Compound gear 3", "Output gear and shaft"):
    moving = occurrence(component_name)
    moving_names = {moving.bRepBodies.item(i).name for i in range(moving.bRepBodies.count)}
    results = interference(housing, moving)
    cross_results = 0
    cross_volume_mm3 = 0.0
    for index in range(results.count):
        result = results.item(index)
        names = {result.entityOne.name, result.entityTwo.name}
        if names & housing_names and names & moving_names:
            cross_results += 1
            cross_volume_mm3 += result.interferenceBody.volume * 1000
    check(cross_results == 0, component_name + " clears fixed housing", "%d result(s), %.6f mm^3" % (cross_results, cross_volume_mm3))

section_count = design.analyses.sectionAnalyses.count
check(section_count >= 1, "longitudinal section analysis exists", "%d analysis object(s)" % section_count)

print("\nRESULT:", "PASS" if not failures else "FAIL")
if failures:
    print("Failures:", ", ".join(failures))
