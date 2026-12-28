---
title: FBX mesh naming heuristics
description: Keyword-to-material-family rules for classifying meshes imported from automotive FBX files.
tags: [fbx, import, naming, mesh, material, pbr, car, vehicle]
source: [curated]
kanzi_version: 4.1.0-alpha2
---
FBX Mesh Naming Heuristics

PURPOSE
Automotive FBX files usually follow a consistent naming scheme for their meshes. When the user asks to "apply good materials to the imported car", you can assign materials in bulk by matching mesh names against these keyword rules instead of asking the user to identify every part.

KEYWORD → MATERIAL FAMILY

  Body, Carpaint, EXT_Carpaint               → Exterior paint
                                               PBR: MetallicFactor 0.9, RoughnessFactor 0.1
  Glass, glass, Window                       → Glass
                                               PBR: MetallicFactor 0.0, RoughnessFactor 0.05
  Wheel, Rim, Chrome                         → Wheel rim / chrome
                                               PBR: MetallicFactor 0.95, RoughnessFactor 0.15
  Tire, Rubber                               → Tire rubber
                                               PBR: MetallicFactor 0.0, RoughnessFactor 0.9
  Interior, Seat, Dashboard                  → Interior trim
                                               PBR: MetallicFactor 0.1, RoughnessFactor 0.6
  Light, Lamp, Headlight, Body_Light         → Lamp housing
                                               PBR: MetallicFactor 0.5, RoughnessFactor 0.3

MATCHING RULES
  1. Match case-insensitively.
  2. When a name hits multiple keywords, prefer the more specific one. `EXT_Carpaint` wins over `Body` → exterior paint, not generic body.
  3. Position prefixes `FL_`, `FR_`, `BL_`, `BR_`, `RL_`, `RR_` indicate placement, not material family. Strip them before matching.
  4. Unmatched meshes get a default PBR material — mid metallic, mid roughness — and flag them for the user to refine.

EXAMPLE
For the meshes in a typical `CarG.fbx`:

  Exterior paint (10)   Car_Body, Car_Carpaint, BL_Door_Body, FL_Door_Body,
                        BR_Door_Body, FR_Door_Body,
                        BL_Door_EXT_Carpaint, FL_Door_EXT_Carpaint,
                        BR_Door_EXT_Carpaint, FR_Door_EXT_Carpaint
  Glass (5)             Car_Glass, BL_Door_glass, FL_Door_glass,
                        BR_Door_glass, FR_Door_glass
  Lamps (1)             Car_Body_Light
  Wheel rim (1)         Wheel
  Tire (1)              Tire
  Default / unmatched   Trunk_Body, Trunk_EXT_Carpaint

TOOL WIRING
For each group, create one material instance that all meshes in the group reference — not one per mesh. Use `create_material` (PhysicallyBased type) to create new PBR instances, then assign them to each group with `set_property` targeting each mesh's `Node3D.Material`.
