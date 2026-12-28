---
title: Vehicle part semantics
description: Conventional part-family names for imported vehicle FBX meshes — doors, wheels, trunk, paint, glass, lights, interior.
tags: [fbx, import, vehicle, car, part, mesh, door, wheel, glass]
source: [curated]
kanzi_version: 4.1.0-alpha2
---
Vehicle Part Semantics

PURPOSE
When a user imports a vehicle model and asks for per-part behaviour (open the doors, spin the wheels, change the paint colour), the mesh or node names usually follow a small set of conventions. This reference lists the conventions we have seen in automotive HMI projects so you can map a request like "open the front-left door" onto the right node or material without a second clarification round.

Names vary by DCC tool and by car-model vendor. The patterns below are common but not universal — if none match, ask the user which mesh corresponds to the part.

STRUCTURAL ROOT (not movable)
  vehicle_root         Naming patterns: FBX_Car_Wrap, Car_old2, Root, <ModelName>_Root

MATERIAL FAMILIES (not movable — per-material, not per-mesh)
  exterior_paint       Pattern: CarPaint, Hood, Body, *_Carpaint, EXT_Carpaint
  glass                Pattern: GlassWinds, BlueGlass, *_Glass, Window
  lamp_lens            Pattern: GlassLights, GlassLightsLens, GlassMatRedLights, GlassRedLights
  lamp_emissive        Pattern: LightEmissiveBack, GlassMatRedLightsGlow, *_Light
  interior_trim        Pattern: Seats, Dash, Doorint, Meter, Interior_floor, intCarpet
  tires                Pattern: Rubber, WheelTireBump, Undercarriage
  wheel_trim           Pattern: WheelChrome, WheelLogoPorsche, WheelRimCarbon, Mirror, Chrome, Aluminum

MOVABLE PARTS (per-mesh, animated via transforms or state managers)
  door_fl / door_fr / door_rl / door_rr   — hinge-axis rotation
                       Pattern: DoorFL, DoorFR, DoorRL, DoorRR, FL_Door, FR_Door, ...
  trunk_lid            — hinge-axis rotation
                       Pattern: TrunkLid, Trunk
  wheel_fl / wheel_fr / wheel_rl / wheel_rr — axle-axis rotation
                       Pattern: WheelFL, WheelFR, WheelRL, WheelRR, FL_Wheel, ...

PREFIX CONVENTIONS
Prefixes indicate position, not material family:
  FL  front-left        FR  front-right
  BL  back-left         BR  back-right
  RL  rear-left         RR  rear-right

So `BL_Door_EXT_Carpaint` is the back-left door's exterior paint mesh — structurally it's part of the BL door, but its material family is exterior paint.

DISAMBIGUATION
When multiple patterns could match, prefer the more specific one. For example `Body_Light` matches both exterior paint (Body) and lamp (Light) — it is almost certainly a lamp housing, so the lamp match wins.

USING THIS REFERENCE
When the user asks to "open the doors" on an imported vehicle:
  1. `list_properties(target_kind='node')` or a name search to identify the door nodes (look for DoorFL / DoorFR / DoorRL / DoorRR or the FL_Door... form).
  2. Apply the transform or state manager on each door node.

When the user asks to "change the car colour":
  1. Find the material instance — its name usually includes CarPaint, Body, or *_Carpaint.
  2. Set `BaseColorFactor` or `Diffuse` on the material resource (depending on material type).
