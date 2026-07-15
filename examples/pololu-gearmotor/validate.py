"""Validate the active Pololu gearmotor showcase inside Fusion 360.

Checks the published external contract, assembly ownership and placement,
reconstructed drivetrain support, gear mesh and bearing clearances, whole-
assembly interference, section-analysis state, and the restored hero view.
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
    for index in range(root.occurrences.count):
        candidate = root.occurrences.item(index)
        if candidate.component.name == name:
            return candidate
    raise RuntimeError("Missing component: " + name)


def body(component_name, body_name):
    occ = occurrence(component_name)
    for index in range(occ.bRepBodies.count):
        candidate = occ.bRepBodies.item(index)
        if candidate.name == body_name:
            return candidate
    raise RuntimeError("Missing body: %s/%s" % (component_name, body_name))


def dimensions_mm(entity):
    box = entity.boundingBox
    return tuple((b - a) * 10 for a, b in zip(
        (box.minPoint.x, box.minPoint.y, box.minPoint.z),
        (box.maxPoint.x, box.maxPoint.y, box.maxPoint.z),
    ))


def z_bounds_mm(entity):
    box = entity.boundingBox
    return box.minPoint.z * 10, box.maxPoint.z * 10


def near(actual, expected, tolerance=0.02):
    return abs(actual - expected) <= tolerance


def minimum_distance_mm(first, second):
    return app.measureManager.measureMinimumDistance(first, second).value * 10


def interference(first, second):
    entities = adsk.core.ObjectCollection.create()
    entities.add(first)
    entities.add(second)
    return design.analyzeInterference(design.createInterferenceInput(entities))


def cross_interferences(first_occurrence, second_occurrence):
    results = interference(first_occurrence, second_occurrence)
    first_names = {first_occurrence.bRepBodies.item(i).name for i in range(first_occurrence.bRepBodies.count)}
    second_names = {second_occurrence.bRepBodies.item(i).name for i in range(second_occurrence.bRepBodies.count)}
    cross = []
    for index in range(results.count):
        result = results.item(index)
        names = {result.entityOne.name, result.entityTwo.name}
        if names & first_names and names & second_names:
            cross.append(result)
    return cross


expected_bodies = {
    "Motor": 8,
    "Gearbox housing": 10,
    "Input rotor": 4,
    "Compound gear 1": 3,
    "Compound gear 2": 3,
    "Compound gear 3": 3,
    "Output gear and shaft": 3,
}
actual_bodies = {
    root.occurrences.item(i).component.name: root.occurrences.item(i).bRepBodies.count
    for i in range(root.occurrences.count)
}
check(actual_bodies == expected_bodies, "seven-part, 34-body assembly hierarchy", str(actual_bodies))
check(root.bRepBodies.count == 0, "root component owns no loose bodies", "%d body(s)" % root.bRepBodies.count)
translations = [root.occurrences.item(i).transform.translation.length * 10 for i in range(root.occurrences.count)]
check(max(translations) < 1e-6, "all occurrences remain at the authored origin", str([round(value, 6) for value in translations]))

expected_spacer_spans = {
    "Front-middle gearbox spacer 1": (0.7, 3.9),
    "Front-middle gearbox spacer 2": (0.7, 3.9),
    "Middle-rear gearbox spacer 1": (4.6, 8.3),
    "Middle-rear gearbox spacer 2": (4.6, 8.3),
}
housing_occurrence = occurrence("Gearbox housing")
actual_spacer_names = {
    housing_occurrence.bRepBodies.item(index).name
    for index in range(housing_occurrence.bRepBodies.count)
    if "gearbox spacer" in housing_occurrence.bRepBodies.item(index).name.lower()
}
check(
    actual_spacer_names == set(expected_spacer_spans),
    "two segmented tie spacers occupy each plate bay",
    ", ".join(sorted(actual_spacer_names)),
)
if actual_spacer_names == set(expected_spacer_spans):
    actual_spans = {name: z_bounds_mm(body("Gearbox housing", name)) for name in actual_spacer_names}
    check(
        all(all(near(actual, expected) for actual, expected in zip(actual_spans[name], expected_spacer_spans[name])) for name in actual_spacer_names),
        "tie spacers stop at plate faces instead of crossing the middle plate",
        str({name: tuple(round(value, 3) for value in actual_spans[name]) for name in sorted(actual_spans)}),
    )
    spacer_plate_interferences = []
    for spacer_name in sorted(actual_spacer_names):
        for plate_name in ("Front gearbox plate", "Middle gearbox plate", "Rear gearbox plate"):
            results = interference(body("Gearbox housing", spacer_name), body("Gearbox housing", plate_name))
            if results.count:
                spacer_plate_interferences.append("%s / %s: %d" % (spacer_name, plate_name, results.count))
    check(
        not spacer_plate_interferences,
        "tie spacers have no solid overlap with any gearbox plate",
        "; ".join(spacer_plate_interferences) if spacer_plate_interferences else "0 interference results",
    )

expected_parameters = {
    "gearboxWidth": 12.0,
    "gearboxHeight": 10.0,
    "gearboxLength": 9.0,
    "motorLength": 15.0,
    "outputShaftDiameter": 3.0,
    "outputShaftLength": 9.0,
    "rearShaftDiameter": 1.0,
    "rearShaftLength": 4.5,
}
actual_parameters = {
    design.userParameters.item(i).name: design.userParameters.item(i).value * 10
    for i in range(design.userParameters.count)
}
check(
    set(actual_parameters) == set(expected_parameters)
    and all(near(actual_parameters[name], value, 0.001) for name, value in expected_parameters.items()),
    "eight published external parameters",
    str({name: round(actual_parameters.get(name, -1), 3) for name in sorted(expected_parameters)}),
)

motor_dims = dimensions_mm(body("Motor", "15 mm motor can"))
plate_dims = dimensions_mm(body("Gearbox housing", "Front gearbox plate"))
boss_dims = dimensions_mm(body("Gearbox housing", "Output bearing boss"))
shaft_dims = dimensions_mm(body("Output gear and shaft", "3 mm D output shaft"))
rotor_shaft = body("Input rotor", "Continuous 1 mm motor shaft")
rotor_dims = dimensions_mm(rotor_shaft)
rear_cap_max = body("Motor", "Black rear cap").boundingBox.maxPoint.z * 10
rear_extension = rotor_shaft.boundingBox.maxPoint.z * 10 - rear_cap_max
check(all(near(a, e) for a, e in zip(motor_dims, (12, 10, 15))), "motor can is 12 x 10 x 15 mm", str(tuple(round(v, 3) for v in motor_dims)))
check(all(near(a, e) for a, e in zip(plate_dims, (12, 10, 0.7))), "front plate is 12 x 10 x 0.7 mm", str(tuple(round(v, 3) for v in plate_dims)))
check(near(boss_dims[0], 4) and near(boss_dims[1], 4), "output bearing boss is 4 mm diameter", str(tuple(round(v, 3) for v in boss_dims)))
check(near(shaft_dims[0], 2.5) and near(shaft_dims[1], 3) and near(shaft_dims[2], 9), "output is a 3 mm x 9 mm D-shaft with 2.5 mm flat", str(tuple(round(v, 3) for v in shaft_dims)))
check(near(rotor_dims[0], 1) and near(rotor_dims[1], 1) and near(rear_extension, 4.5), "continuous 1 mm motor shaft preserves 4.5 mm rear extension", "diameter %.3f mm, extension %.3f mm" % (rotor_dims[0], rear_extension))
can_volume_mm3 = body("Motor", "15 mm motor can").volume * 1000
check(350 < can_volume_mm3 < 500, "motor can is a hollow shell, not a solid block", "%.3f mm^3" % can_volume_mm3)

ratio = (31 * 33 * 35 * 34) / (16 * 14 * 13 * 14)
check(abs(ratio - 29.86) < 0.01, "published four-stage ratio", "%.4f:1" % ratio)

module_mm = 0.11
centers = ((0.0, 0.0), (1.923, 1.771), (3.846, 0.0), (1.923, -1.856), (0.0, 0.0))
stages = ((16, 31), (14, 33), (13, 35), (14, 34))
pairs = (
    ("Input rotor", "Stage 1 pinion (16T)", "Compound gear 1", "Stage 1 gear (31T)"),
    ("Compound gear 1", "Stage 2 pinion (14T)", "Compound gear 2", "Stage 2 gear (33T)"),
    ("Compound gear 2", "Stage 3 pinion (13T)", "Compound gear 3", "Stage 3 gear (35T)"),
    ("Compound gear 3", "Stage 4 pinion (14T)", "Output gear and shaft", "Stage 4 output gear (34T)"),
)
for index, ((a, b), (pinion_teeth, gear_teeth), pair) in enumerate(zip(zip(centers, centers[1:]), stages, pairs), 1):
    actual = math.dist(a, b)
    nominal = module_mm * (pinion_teeth + gear_teeth) / 2
    radial_allowance = actual - nominal
    first_gear = body(pair[0], pair[1])
    second_gear = body(pair[2], pair[3])
    solid_clearance = minimum_distance_mm(first_gear, second_gear)
    overlap = min(first_gear.boundingBox.maxPoint.z, second_gear.boundingBox.maxPoint.z) - max(first_gear.boundingBox.minPoint.z, second_gear.boundingBox.minPoint.z)
    results = interference(first_gear, second_gear)
    check(0.015 <= radial_allowance <= 0.05, "stage %d center spacing" % index, "%.3f mm (%.3f mm radial allowance)" % (actual, radial_allowance))
    check(overlap * 10 >= 1.09, "stage %d has full axial mesh overlap" % index, "%.3f mm" % (overlap * 10))
    check(results.count == 0 and solid_clearance >= 0.015, "stage %d has positive solid tooth clearance" % index, "%d interference result(s), %.3f mm minimum" % (results.count, solid_clearance))

shaft_spans = (
    ("Compound gear 1", "Compound shaft 1", (3.9, 9.0), "middle and rear plates"),
    ("Compound gear 2", "Compound shaft 2", (2.5, 6.1), "middle plate"),
    ("Compound gear 3", "Compound shaft 3", (0.0, 4.6), "front and middle plates"),
)
for component_name, shaft_name, expected, support in shaft_spans:
    actual = z_bounds_mm(body(component_name, shaft_name))
    check(all(near(a, e) for a, e in zip(actual, expected)), shaft_name + " reaches " + support, "%.3f to %.3f mm" % actual)

bearing_pairs = (
    ("Output gear and shaft", "3 mm D output shaft", "Gearbox housing", "Front gearbox plate", 0.10),
    ("Input rotor", "Continuous 1 mm motor shaft", "Gearbox housing", "Rear gearbox plate", 0.10),
    ("Input rotor", "Continuous 1 mm motor shaft", "Motor", "15 mm motor can", 0.15),
    ("Input rotor", "Continuous 1 mm motor shaft", "Motor", "Black rear cap", 0.15),
    ("Compound gear 1", "Compound shaft 1", "Gearbox housing", "Middle gearbox plate", 0.10),
    ("Compound gear 1", "Compound shaft 1", "Gearbox housing", "Rear gearbox plate", 0.10),
    ("Compound gear 2", "Compound shaft 2", "Gearbox housing", "Middle gearbox plate", 0.10),
    ("Compound gear 3", "Compound shaft 3", "Gearbox housing", "Front gearbox plate", 0.10),
    ("Compound gear 3", "Compound shaft 3", "Gearbox housing", "Middle gearbox plate", 0.10),
)
for moving_component, moving_body, fixed_component, fixed_body, expected in bearing_pairs:
    clearance = minimum_distance_mm(body(moving_component, moving_body), body(fixed_component, fixed_body))
    check(near(clearance, expected, 0.005), moving_body + " clears " + fixed_body, "%.3f mm radial clearance" % clearance)

cross_pair_count = 0
cross_result_count = 0
for first_index in range(root.occurrences.count):
    for second_index in range(first_index + 1, root.occurrences.count):
        first = root.occurrences.item(first_index)
        second = root.occurrences.item(second_index)
        results = cross_interferences(first, second)
        cross_pair_count += 1
        cross_result_count += len(results)
check(cross_result_count == 0, "all component pairs are free of solid interference", "%d result(s) across %d pair checks" % (cross_result_count, cross_pair_count))

sections = design.analyses.sectionAnalyses
check(sections.count == 1 and sections.item(0).name == "Longitudinal center section", "one named longitudinal section analysis exists", "%d analysis object(s)" % sections.count)
all_visible = all(root.occurrences.item(i).isLightBulbOn for i in range(root.occurrences.count)) and all(
    root.occurrences.item(i).bRepBodies.item(j).isLightBulbOn
    for i in range(root.occurrences.count)
    for j in range(root.occurrences.item(i).bRepBodies.count)
)
check(all_visible, "all components and bodies are restored visible")
check(not sections.item(0).isLightBulbOn, "section analysis is off in restored hero view")
check(ui.activeSelections.count == 0, "no active selection obscures the final view")

print("\nRESULT:", "PASS" if not failures else "FAIL")
if failures:
    print("Failures:", ", ".join(failures))
