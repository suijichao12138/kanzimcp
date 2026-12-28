---
title: Blender pipeline architecture
description: Internal architecture of the Blender-to-Kanzi import pipeline: export script, bundle format, DTO/planner/executor layers, and extension points.
tags: [blender, pipeline, architecture, bundle, dto, planner, executor, export, import]
---
Blender Pipeline Architecture

OVERVIEW
The Blender→Kanzi pipeline is a two-stage process:
  1. Export: A Python script (export_pipeline.py) runs inside Blender and writes a bundle to disk
  2. Import: C# code reads the bundle and applies it to the Kanzi Studio project

EXPORT STAGE
Script: Resources/Blender/export_pipeline.py (embedded resource, extracted to %TEMP% at runtime)
Runner: BlenderProcessRunner — launches `blender --background --python <script> -- --output-dir <dir>`
  - Uses IDispatcherService.PumpWhile to pump the WPF message loop during WaitForExit so Studio stays responsive
  - Captures stdout/stderr for error reporting

The script produces a bundle directory with:
  manifest.json    — {version, blender_version, export_time, validation: {errors[], warnings[]}}
  lights.json      — [{name, type, color, intensity, position, rotation, attenuation}]
  materials.json   — [{name, baseColor, roughness, metallic, clearCoat, clearCoatRoughness, textures: {baseColor, normal, roughness, metallic, emissive}, inputs: {baseColorLinked, normalLinked, emissiveLinked}}]
  scene.hdr        — equirectangular HDRI from Cycles bake (optional)
  background.png   — world background image (optional)
  *.png / *.jpg    — texture images referenced by materials

IMPORT STAGE — 3-TIER ARCHITECTURE
The import side follows a DTO → Planner → Executor pattern:

  1. DTO Layer (Services/Blender/)
     - BlenderManifest — root deserialization target for manifest.json
     - BlenderLight, BlenderMaterial — per-element DTOs for lights.json / materials.json
     - BlenderCamera, BlenderEnvironment — camera and environment DTOs
     - Convenience properties (e.g., NormalTexture, RoughnessTexture) map from the Textures dictionary

  2. Planner Layer (Services/Kanzi/BlenderMapping/)
     - MaterialImportPlanner — translates BlenderMaterial → MaterialImportPlan
       - Reads HSL Base Color directly from the export script output (no sRGB→HSL conversion needed)
       - Selects PhysicallyBased vs PhysicallyBasedClearCoat based on Clear Coat value
       - Resolves texture file paths relative to the bundle directory
     - LightImportPlanner — translates BlenderLight → LightImportPlan (returns null for unmappable types)
       - Normalizes color with HDR intensity
       - Sets default attenuation for point lights (Constant=2)

  3. Executor Layer (Services/Tools/BlenderToolExecutor.cs)
     - Orchestrates the apply phases via ExecuteImportBlenderExport
     - Delegates to IKanziStudioService for Kanzi API calls
     - Tracks per-element outcomes (ApplyLightOutcome, ApplyMaterialOutcome, etc.)
     - Formats a human-readable report at the end

PHASE ORDER
  Phase 1: apply_blender_geometry   — FBX import as active viewport scene
  Phase 2: apply_blender_lights     — create LightNode instances
  Phase 2.5: rebind_mesh_materials  — swap FBX-default materials for PBR materials
  Phase 3: apply_blender_materials  — create PBR material instances + textures
  Phase 4: set_blender_shader_defines — set KANZI_SHADER_NUM_* from light counts
  Phase 5: apply_blender_environment — import HDRI as cubemaps
  Phase 6: apply_blender_background — create inside-out sky sphere
  Phase 7: apply_blender_camera     — import active scene camera

Phase 2.5 (mesh-material rebinding) runs between lights and materials because it needs the prefab to exist (from Phase 1) but runs before Phase 3 creates the PBR materials — the rebinding is done by name, and the materials are created immediately after.

MESH-MATERIAL REBINDING
After FBX import, mesh nodes reference auto-generated materials (e.g., "Material.005"). The rebinding step:
  1. Enumerates all MeshNode instances in the imported prefab
  2. For each mesh, reads its current material reference
  3. Matches the current material name to a PBR material name using 3-tier matching:
     - Exact match
     - Stripped suffix: remove _0, _1, _2, _Material, " (1)", " (2)" etc.
     - Substring match
  4. If a match is found and the target PBR material exists in the Material Library, rebinds the mesh

TEXTURE IMPORT (GENERIC METHOD)
All five texture channels use a single generic method: ApplyMaterialTexture
  Parameters: plan, outcome, texturePath, propertyName, preprocessorDefine, TextureSlot
  Steps:
    1. Import texture file into Kanzi project (or reuse if already imported)
    2. Enable preprocessor define on material TYPE
    3. Call MaterialTypeSyncWithUniforms() (with dispatcher flush)
    4. Bind texture to material INSTANCE property

  The TextureSlot enum (BaseColor, Normal, Roughness, Metallic, Emissive) maps outcomes to the correct ApplyMaterialOutcome fields via StoreTextureOutcome.

EXTENSION POINTS
To add a new texture channel:
  1. export_pipeline.py: Add extraction logic in extract_principled_material
  2. BlenderBundleDto: Add convenience property
  3. MaterialImportPlan: Add field + constructor parameter
  4. MaterialImportPlanner: Resolve path and pass to constructor
  5. BlenderToolExecutor: Add TextureSlot enum value + StoreTextureOutcome case
  6. Knowledge entries: Update blender-material-mapping and blender-shader-defines

To add a new import phase:
  1. Add tool name to SupportedTools array
  2. Add Execute method + switch case
  3. Add GetDescription entry
  4. Add ToolDefinitions.json entry
  5. Insert into ExecuteImportBlenderExport at the correct phase position
