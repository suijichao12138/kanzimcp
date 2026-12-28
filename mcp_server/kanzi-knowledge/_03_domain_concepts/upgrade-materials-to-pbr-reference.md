---
title: Upgrade materials to PBR reference
description: Detailed behavior of the upgrade_materials_to_pbr tool — what it does, what it does NOT do, and correct follow-up actions.
tags: [pbr, material, upgrade, phong, smart-physically-based, appearance]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Upgrade Materials to PBR — Reference

WHAT THE TOOL DOES
upgrade_materials_to_pbr(prefab_name) performs a bulk upgrade of all materials used by mesh nodes in the specified imported prefab:

1. Loads the SmartPhysicallyBased material type from the Kanzi Asset Library (if not already in the project).
2. Finds all mesh nodes in the prefab and collects their material references.
3. For each material:
   - If already PBR (PhysicallyBased, SmartPhysicallyBased, PhysicallyBasedClearCoat, etc.) → SKIPPED.
   - If Phong/VertexPhong → upgraded IN-PLACE to SmartPhysicallyBased:
     - DiffuseFactor → BaseColorFactor
     - DiffuseTexture → BaseColorTexture
     - NormalTexture → NormalTexture
     - EmissiveFactor → EmissiveFactor
     - EmissiveTexture → EmissiveTexture
     - SpecularExponent → RoughnessFactor (inverse mapping)
     - MetallicFactor set to 0.0 (Phong materials are typically dielectric)
4. Returns a summary listing upgraded and skipped materials, plus the available appearance presets.

CRITICAL: The tool changes the material type IN-PLACE. Mesh node references are preserved automatically — no manual reassignment needed.

WHAT THE TOOL DOES NOT DO
- Does NOT create new material instances. It modifies existing materials.
- Does NOT set appearance presets. After upgrade, materials have default PBR values (non-metallic, mid-roughness). Use set_material_appearance to apply a preset.
- Does NOT set preprocessor definitions (KANZI_SHADER_*). If the SmartPhysicallyBased shader requires defines that are missing (e.g., KANZI_SHADER_RECEIVE_SSR, KANZI_SHADER_RECEIVE_SSAO), shader compilation will fail. Use set_preprocessor_definition to fix.
- Does NOT add lighting. PBR materials require at least one light in the scene to be visible.

CORRECT WORKFLOW AFTER upgrade_materials_to_pbr
1. Call set_material_appearance for each material with an appropriate preset.
2. If shader compilation errors appear (missing KANZI_SHADER_* macros), call list_preprocessor_definitions to inspect current values, then set_preprocessor_definition to fix.
3. Ensure the scene has at least one light source.

COMMON MISTAKES
- DO NOT call create_material after upgrade_materials_to_pbr for the same materials. The upgrade already changed them to SmartPhysicallyBased — creating new materials is redundant and will not affect the mesh nodes.
- DO NOT manually set BaseColorFactor, RoughnessFactor, MetallicFactor after upgrade_materials_to_pbr. Use set_material_appearance instead — it is deterministic and handles all property names correctly.
- DO NOT assume the upgrade adds textures or lighting. It only maps existing Phong properties to their PBR equivalents.

SHADER COMPILATION ERRORS AFTER UPGRADE
When upgrading to SmartPhysicallyBased, the shader may reference preprocessor macros that are not yet defined in the material type. Common missing macros:
- KANZI_SHADER_RECEIVE_SSR (screen-space reflections)
- KANZI_SHADER_RECEIVE_SSAO (screen-space ambient occlusion)
- KANZI_SHADER_MORPH_TARGET_COUNT (morph targets)
- KANZI_SHADER_SKINNING_BONE_COUNT (skeletal animation)

Fix: call set_preprocessor_definition(material_type_name="SmartPhysicallyBased", key="KANZI_SHADER_RECEIVE_SSR", value=0) for each missing macro. Set to 0 to disable the feature, or 1 to enable it if the scene has the corresponding render passes.

AVAILABLE APPEARANCE PRESETS
chrome, brushed_metal, gold, copper, glass, matte_black, car_paint_red, car_paint_blue, car_paint_white, rubber, plastic_white, plastic_black, wood, concrete, fabric