"""Build a Pololu-style micro metal gearmotor showcase in Fusion 360.

External dimensions follow Pololu's April 2024 dimensioned drawing for
precious-metal-brush micro metal gearmotors without an encoder. Internal gear
placement, bearing clearances, and the simplified motor rotor are
engineering reconstructions because they are not dimensioned in the public
drawing.

Run through fusion_execute_python; `app`, `ui`, and `adsk` are preloaded.
"""

import math
import adsk.core
import adsk.fusion


doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
part = root

P = adsk.core.Point3D.create
V = adsk.core.ValueInput.createByReal
C = adsk.core.Color.create
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

# Published dimensions are stored as named parameters even where the demo
# geometry uses direct numeric values for a compact, robust script.
params = design.userParameters
for name, expression, comment in (
    ("gearboxWidth", "12 mm", "Published gearbox width"),
    ("gearboxHeight", "10 mm", "Published gearbox height"),
    ("gearboxLength", "9 mm", "Published gearbox length for non-1000:1 ratios"),
    ("motorLength", "15 mm", "Published motor-can length"),
    ("outputShaftDiameter", "3 mm", "Published D-shaft diameter"),
    ("outputShaftLength", "9 mm", "Published D-shaft length"),
    ("rearShaftDiameter", "1 mm", "Published extended rear shaft diameter"),
    ("rearShaftLength", "4.5 mm", "Published item #2202 rear shaft extension"),
):
    params.add(name, adsk.core.ValueInput.createByString(expression), "mm", comment)

lib = app.materialLibraries.itemByName("Fusion Appearance Library")


def appearance(source_name, local_name):
    source = lib.appearances.itemByName(source_name)
    if source is None:
        raise RuntimeError("Missing Fusion appearance: " + source_name)
    return design.appearances.addByCopy(source, local_name)


BRASS = appearance("Brass - Polished", "Gearmotor brass")
STEEL = appearance("Stainless Steel - Satin", "Gearmotor stainless steel")
GEAR_STEEL = appearance("Steel - Satin", "Gear steel")
BLACK = appearance("Plastic - Matte (Black)", "Rear-cap plastic")
COPPER = appearance("Copper - Polished", "Terminal copper")


def new_component(name):
    occurrence = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occurrence.component.name = name
    return occurrence.component


def plane_at(z, name):
    if abs(z) < 1e-9:
        return part.xYConstructionPlane
    inp = part.constructionPlanes.createInput()
    inp.setByOffset(part.xYConstructionPlane, V(z))
    plane = part.constructionPlanes.add(inp)
    plane.name = name
    plane.isLightBulbOn = False
    return plane


def sketch_at(z, name):
    sketch = part.sketches.add(plane_at(z, name + " plane"))
    sketch.name = name
    return sketch


def finish_feature(feature, name, material):
    feature.name = name
    for i in range(feature.bodies.count):
        body = feature.bodies.item(i)
        body.name = name if feature.bodies.count == 1 else "%s %d" % (name, i + 1)
        body.appearance = material
    return feature


def extrude(profile_or_profiles, distance, operation, name, material=None):
    features = part.features.extrudeFeatures
    inp = features.createInput(profile_or_profiles, operation)
    inp.setDistanceExtent(False, V(distance))
    if operation == CUT:
        # Assembly-context cuts must never consume bodies from neighboring
        # components. Without explicit participants Fusion cuts every
        # intersected body, including shafts passing through housing bores.
        inp.participantBodies = [part.bRepBodies.item(i) for i in range(part.bRepBodies.count)]
    feature = features.add(inp)
    if material is not None:
        finish_feature(feature, name, material)
    else:
        feature.name = name
    return feature


def rounded_rect_profile(sketch, width, height, radius, cx=0, cy=0):
    hw, hh, r = width / 2, height / 2, radius
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    lines.addByTwoPoints(P(cx - hw + r, cy + hh, 0), P(cx + hw - r, cy + hh, 0))
    arcs.addByCenterStartSweep(P(cx + hw - r, cy + hh - r, 0), P(cx + hw - r, cy + hh, 0), -math.pi / 2)
    lines.addByTwoPoints(P(cx + hw, cy + hh - r, 0), P(cx + hw, cy - hh + r, 0))
    arcs.addByCenterStartSweep(P(cx + hw - r, cy - hh + r, 0), P(cx + hw, cy - hh + r, 0), -math.pi / 2)
    lines.addByTwoPoints(P(cx + hw - r, cy - hh, 0), P(cx - hw + r, cy - hh, 0))
    arcs.addByCenterStartSweep(P(cx - hw + r, cy - hh + r, 0), P(cx - hw + r, cy - hh, 0), -math.pi / 2)
    lines.addByTwoPoints(P(cx - hw, cy - hh + r, 0), P(cx - hw, cy + hh - r, 0))
    arcs.addByCenterStartSweep(P(cx - hw + r, cy + hh - r, 0), P(cx - hw, cy + hh - r, 0), -math.pi / 2)
    return sketch.profiles.item(0)


def add_rounded_body(z, length, width, height, radius, name, material, cx=0, cy=0):
    sketch = sketch_at(z, name + " sketch")
    profile = rounded_rect_profile(sketch, width, height, radius, cx, cy)
    feature = extrude(profile, length, NEW, name, material)
    sketch.isVisible = False
    return feature.bodies.item(0)


def add_cross_recess(z, depth, x, y, width, thickness, target_body, name):
    """Cut a shallow Phillips-style cross into one screw head only."""
    sketch = sketch_at(z, name + " sketch")
    half_width, half_thickness = width / 2, thickness / 2
    points = (
        (-half_width, -half_thickness), (-half_thickness, -half_thickness),
        (-half_thickness, -half_width), (half_thickness, -half_width),
        (half_thickness, -half_thickness), (half_width, -half_thickness),
        (half_width, half_thickness), (half_thickness, half_thickness),
        (half_thickness, half_width), (-half_thickness, half_width),
        (-half_thickness, half_thickness), (-half_width, half_thickness),
    )
    lines = sketch.sketchCurves.sketchLines
    for index, (px, py) in enumerate(points):
        qx, qy = points[(index + 1) % len(points)]
        lines.addByTwoPoints(P(x + px, y + py, 0), P(x + qx, y + qy, 0))
    features = part.features.extrudeFeatures
    inp = features.createInput(sketch.profiles.item(0), CUT)
    inp.setDistanceExtent(False, V(depth))
    inp.participantBodies = [target_body]
    feature = features.add(inp)
    feature.name = name
    sketch.isVisible = False


def gear_radii(teeth, module=0.011):
    """Return simplified root/outer radii for a metric spur gear, in cm."""
    return module * (teeth - 2.5) / 2, module * (teeth + 1.0) / 2


def mesh_phases(pinion_center, pinion_teeth, gear_center):
    """Return pinion/gear phases with a tooth centered on the mating gap."""
    px, py = pinion_center
    gx, gy = gear_center
    centerline = math.atan2(gy - py, gx - px)
    pinion_phase = centerline - math.pi / pinion_teeth
    gear_phase = centerline + math.pi
    return pinion_phase, gear_phase


def add_cylinder(z, length, radius, x, y, name, material):
    sketch = sketch_at(z, name + " sketch")
    sketch.sketchCurves.sketchCircles.addByCenterRadius(P(x, y, 0), radius)
    feature = extrude(sketch.profiles.item(0), length, NEW, name, material)
    sketch.isVisible = False
    return feature.bodies.item(0)


def add_box(z, length, width, height, x, y, name, material):
    sketch = sketch_at(z, name + " sketch")
    lines = sketch.sketchCurves.sketchLines
    lines.addTwoPointRectangle(P(x - width / 2, y - height / 2, 0), P(x + width / 2, y + height / 2, 0))
    feature = extrude(sketch.profiles.item(0), length, NEW, name, material)
    sketch.isVisible = False
    return feature.bodies.item(0)


def add_gear(z, length, x, y, root_radius, outer_radius, teeth, phase, name, material):
    sketch = sketch_at(z, name + " sketch")
    lines = sketch.sketchCurves.sketchLines
    points = []
    for tooth in range(teeth):
        base = phase + tooth * 2 * math.pi / teeth
        for fraction, radius in (
            (0.0, root_radius),
            (0.18, root_radius),
            (0.31, outer_radius),
            (0.69, outer_radius),
            (0.82, root_radius),
            (1.0, root_radius),
        ):
            angle = base + fraction * 2 * math.pi / teeth
            points.append(P(x + radius * math.cos(angle), y + radius * math.sin(angle), 0))
    for i, point in enumerate(points):
        lines.addByTwoPoints(point, points[(i + 1) % len(points)])
    feature = extrude(sketch.profiles.item(0), length, NEW, name, material)
    sketch.isVisible = False
    return feature.bodies.item(0)


def add_d_shaft(z, length, radius, flat_x, name, material):
    sketch = sketch_at(z, name + " sketch")
    lines = sketch.sketchCurves.sketchLines
    cutoff = math.acos(flat_x / radius)
    points = []
    steps = 30
    for i in range(steps + 1):
        angle = cutoff + (2 * math.pi - 2 * cutoff) * i / steps
        points.append(P(radius * math.cos(angle), radius * math.sin(angle), 0))
    for i in range(len(points) - 1):
        lines.addByTwoPoints(points[i], points[i + 1])
    lines.addByTwoPoints(points[-1], points[0])
    feature = extrude(sketch.profiles.item(0), length, NEW, name, material)
    sketch.isVisible = False
    return feature.bodies.item(0)


# The model is an assembly, not a bag of root-level bodies. Rigid housings and
# each independently rotating compound gear get their own component.
motor = new_component("Motor")
housing = new_component("Gearbox housing")
input_rotor = new_component("Input rotor")
compound_1 = new_component("Compound gear 1")
compound_2 = new_component("Compound gear 2")
compound_3 = new_component("Compound gear 3")
output = new_component("Output gear and shaft")

# Coordinate convention: Z runs from output shaft toward the rear motor cap.
# Output shaft: published 3 mm diameter, 2.5 mm across the flat, and 9 mm length.
part = output
add_d_shaft(-0.9, 0.9, 0.15, 0.10, "3 mm D output shaft", STEEL)

part = housing
add_cylinder(-0.06, 0.14, 0.20, 0, 0, "Output bearing boss", BRASS)

# Three brass gearbox plates within the published 9 mm gearbox length.
for z, label in ((0.0, "Front gearbox plate"), (0.39, "Middle gearbox plate"), (0.83, "Rear gearbox plate")):
    add_rounded_body(z, 0.07, 1.2, 1.0, 0.08, label, BRASS)

# Pololu's photographs show two diagonal tie-spacer sleeves in each plate bay.
# Each sleeve stops at the middle plate; it must not pass through that solid
# plate as the earlier continuous four-post reconstruction did.
for index, (x, y) in enumerate(((-0.45, 0.32), (0.45, -0.32)), 1):
    add_cylinder(0.07, 0.32, 0.085, x, y, "Front-middle gearbox spacer %d" % index, BRASS)
    add_cylinder(0.46, 0.37, 0.085, x, y, "Middle-rear gearbox spacer %d" % index, BRASS)

# Shaft clearances through the plate stack. Each reconstructed compound shaft
# reaches at least one plate bearing, and the two outer compound shafts are
# supported between adjacent plates instead of floating between their gears.
front_bore_sk = sketch_at(-0.07, "Front-plate bearing bores")
front_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0, 0, 0), 0.16)
front_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0.19230, -0.18560, 0), 0.045)
front_bore_profiles = adsk.core.ObjectCollection.create()
for profile in front_bore_sk.profiles:
    front_bore_profiles.add(profile)
extrude(front_bore_profiles, 0.17, CUT, "Front-plate bearing bores")
front_bore_sk.isVisible = False

middle_bore_sk = sketch_at(0.38, "Middle-plate bearing bores")
for x, y in ((0.19230, 0.17710), (0.38460, 0.0), (0.19230, -0.18560)):
    middle_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y, 0), 0.045)
middle_bore_profiles = adsk.core.ObjectCollection.create()
for profile in middle_bore_sk.profiles:
    middle_bore_profiles.add(profile)
extrude(middle_bore_profiles, 0.09, CUT, "Middle-plate bearing bores")
middle_bore_sk.isVisible = False

rear_bore_sk = sketch_at(0.82, "Rear-plate bearing bores")
rear_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0, 0, 0), 0.060)
rear_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0.19230, 0.17710, 0), 0.045)
rear_bore_profiles = adsk.core.ObjectCollection.create()
for profile in rear_bore_sk.profiles:
    rear_bore_profiles.add(profile)
extrude(rear_bore_profiles, 0.10, CUT, "Rear-plate bearing bores")
rear_bore_sk.isVisible = False

# Published 2x M1.6 mounting pattern, represented as diagonal through-holes.
hole_sk = sketch_at(-0.01, "M1.6 mounting holes")
for x, y in ((-0.45, -0.32), (0.45, 0.32)):
    hole_sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y, 0), 0.08)
hole_profiles = adsk.core.ObjectCollection.create()
for profile in hole_sk.profiles:
    hole_profiles.add(profile)
extrude(hole_profiles, 0.10, CUT, "M1.6 mounting holes")
hole_sk.isVisible = False

# Two exposed steel retaining screw heads align with the diagonal spacer pair.
# Their shallow cross recesses follow the visible Phillips heads in Pololu's
# product photographs.
upper_screw = add_cylinder(-0.045, 0.045, 0.09, -0.45, 0.32, "Upper retaining screw", STEEL)
lower_screw = add_cylinder(-0.045, 0.045, 0.09, 0.45, -0.32, "Lower retaining screw", STEEL)
add_cross_recess(-0.046, 0.022, -0.45, 0.32, 0.12, 0.028, upper_screw, "Upper screw cross recess")
add_cross_recess(-0.046, 0.022, 0.45, -0.32, 0.12, 0.028, lower_screw, "Lower screw cross recess")

# Four compound stages use Pololu's published exact ratio:
# (31×33×35×34) / (16×14×13×14) = 29.86:1. The 0.11 mm module and
# shaft coordinates are reconstructed to fit the published 12×10 mm envelope;
# Pololu does not publish the proprietary internal coordinates or module.
S0 = (0.0, 0.0)
S1 = (0.19230, 0.17710)
S2 = (0.38460, 0.0)
S3 = (0.19230, -0.18560)
phase_1 = mesh_phases(S0, 16, S1)
phase_2 = mesh_phases(S1, 14, S2)
phase_3 = mesh_phases(S2, 13, S3)
phase_4 = mesh_phases(S3, 14, S0)

part = input_rotor
r0, r1 = gear_radii(16)
add_gear(0.66, 0.12, S0[0], S0[1], r0, r1, 16, phase_1[0], "Stage 1 pinion (16T)", BRASS)
# One continuous shaft connects the pinion, reconstructed armature, and the
# published 4.5 mm rear extension. The previous split shaft looked exploded in
# hidden-component views and intersected the solid motor-can placeholder.
add_cylinder(0.60, 2.37, 0.05, 0, 0, "Continuous 1 mm motor shaft", STEEL)
add_cylinder(1.22, 0.92, 0.25, 0, 0, "Reconstructed armature core", GEAR_STEEL)
add_cylinder(2.16, 0.18, 0.16, 0, 0, "Reconstructed commutator", COPPER)

part = compound_1
r0, r1 = gear_radii(31)
add_gear(0.66, 0.12, S1[0], S1[1], r0, r1, 31, phase_1[1], "Stage 1 gear (31T)", GEAR_STEEL)
r0, r1 = gear_radii(14)
add_gear(0.49, 0.12, S1[0], S1[1], r0, r1, 14, phase_2[0], "Stage 2 pinion (14T)", BRASS)
add_cylinder(0.39, 0.51, 0.035, S1[0], S1[1], "Compound shaft 1", STEEL)

part = compound_2
r0, r1 = gear_radii(33)
add_gear(0.49, 0.12, S2[0], S2[1], r0, r1, 33, phase_2[1], "Stage 2 gear (33T)", GEAR_STEEL)
r0, r1 = gear_radii(13)
add_gear(0.25, 0.11, S2[0], S2[1], r0, r1, 13, phase_3[0], "Stage 3 pinion (13T)", BRASS)
add_cylinder(0.25, 0.36, 0.035, S2[0], S2[1], "Compound shaft 2", STEEL)

part = compound_3
r0, r1 = gear_radii(35)
add_gear(0.25, 0.11, S3[0], S3[1], r0, r1, 35, phase_3[1], "Stage 3 gear (35T)", GEAR_STEEL)
r0, r1 = gear_radii(14)
add_gear(0.09, 0.11, S3[0], S3[1], r0, r1, 14, phase_4[0], "Stage 4 pinion (14T)", BRASS)
add_cylinder(0.0, 0.46, 0.035, S3[0], S3[1], "Compound shaft 3", STEEL)

part = output
r0, r1 = gear_radii(34)
add_gear(0.09, 0.11, S0[0], S0[1], r0, r1, 34, phase_4[1], "Stage 4 output gear (34T)", GEAR_STEEL)
add_cylinder(-0.02, 0.22, 0.12, 0, 0, "Output gear axle", STEEL)

# Published 15 mm motor can and 1.2 mm rear-cap depth. The near-capsule
# cross-section follows the product photograph more closely than a boxy fillet.
part = motor
add_rounded_body(0.90, 1.50, 1.20, 1.00, 0.48, "15 mm motor can", STEEL)

# Hollow the cosmetic motor can so the reconstructed rotor occupies real free
# space. Front and rear bearing bores clear the continuous shaft while keeping
# the published 12 x 10 x 15 mm external envelope unchanged.
cavity_sk = sketch_at(0.98, "Motor-can internal cavity")
cavity_profile = rounded_rect_profile(cavity_sk, 1.08, 0.88, 0.42)
extrude(cavity_profile, 1.36, CUT, "Motor-can internal cavity")
cavity_sk.isVisible = False

front_motor_bore_sk = sketch_at(0.89, "Motor front-bearing bore")
front_motor_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0, 0, 0), 0.065)
extrude(front_motor_bore_sk.profiles.item(0), 0.12, CUT, "Motor front-bearing bore")
front_motor_bore_sk.isVisible = False

add_rounded_body(2.40, 0.12, 1.18, 0.98, 0.46, "Black rear cap", BLACK)
rear_motor_bore_sk = sketch_at(2.33, "Motor rear-bearing bore")
rear_motor_bore_sk.sketchCurves.sketchCircles.addByCenterRadius(P(0, 0, 0), 0.065)
extrude(rear_motor_bore_sk.profiles.item(0), 0.20, CUT, "Motor rear-bearing bore")
rear_motor_bore_sk.isVisible = False

# Stamped strengthening ribs on the motor can, based on the product photograph.
for index, x in enumerate((-0.24, 0.24), 1):
    add_box(1.02, 1.15, 0.055, 0.055, x, 0.49, "Motor-can rib %d" % index, STEEL)

# Terminal tabs are visible external features; their fine shape is simplified.
for index, x in enumerate((-0.35, 0.35), 1):
    add_box(2.50, 0.22, 0.12, 0.24, x, 0, "Copper terminal %d" % index, COPPER)
    add_cylinder(2.69, 0.045, 0.035, x, 0.07, "Terminal eye %d" % index, COPPER)

# Hide construction aids across the assembly and frame a clean technical view.
for component_index in range(design.allComponents.count):
    component = design.allComponents.item(component_index)
    for sketch in component.sketches:
        sketch.isVisible = False
    for plane in component.constructionPlanes:
        plane.isLightBulbOn = False
root.originConstructionPoint.isLightBulbOn = False

# Keep a verified longitudinal section in the design for inspection. It stays
# hidden in the hero view and is enabled for the section screenshot.
section_input = design.analyses.sectionAnalyses.createInput(root.yZConstructionPlane, 0.0)
section = design.analyses.sectionAnalyses.add(section_input)
section.name = "Longitudinal center section"
section.isLightBulbOn = False

vp = app.activeViewport
vp.visualStyle = adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
cam = vp.camera
cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
cam.eye = P(5.5, -7.0, -3.2)
cam.target = P(0, 0, 1.0)
cam.upVector = adsk.core.Vector3D.create(0.65, 0.76, 0)
cam.viewExtents = 3.25
cam.isFitView = False
vp.camera = cam
ui.activeSelections.clear()
vp.refresh()

print("Created datasheet-grounded micro metal gearmotor")
print("Components:", design.allComponents.count - 1)
print("Bodies:", sum(design.allComponents.item(i).bRepBodies.count for i in range(design.allComponents.count)))
print("Published external parameters:", params.count)
