---
title: Recipe — Blender to Kanzi import workflow
description: End-to-end steps for exporting a Blender scene and importing lights, materials, geometry, environment, and camera into Kanzi Studio.
tags: [blender, import, pipeline, material, hdri, lighting, pbr]
---
Blender to Kanzi Import Workflow

WHEN TO USE
The user has a Blender scene (.blend) with authored lighting, PBR materials, and/or an environment background, and wants to bring it into a Kanzi Studio project. This is the recommended path for automotive HMI and product visualization scenes that need physically-based rendering.

STEP 0 — CALL `query_knowledge(query="blender import")` FIRST
This returns the current workflow reference. The pipeline evolves — do not reconstruct from memory.

STEP 1 — EXPORT FROM BLENDER
Run `blender_export_scene` with the .blend file path. This launches Blender in background mode, runs the embedded export_pipeline.py, and produces a bundle directory containing:
  - manifest.json — bundle metadata and validation status
  - lights.json — light nodes (type, color, intensity, position, rotation)
  - materials.json — Principled BSDF values and texture file references
  - scene.hdr — equirectangular HDRI (if environment world is set)
  - background.png — background image (if world has a background image)
  - *.png / *.jpg — texture files referenced by materials (base color, normal, roughness, metallic, emissive)

Optional parameters:
  - bundle_output_dir — override the default output directory
  - samples — Cycles bake samples (default 128)
  - skip_hdri — skip HDRI bake (faster, no environment lighting)
  - skip_background — skip background image export

STEP 2 — ONE-CALL IMPORT (RECOMMENDED)
Call `import_blender_export` with the bundle directory path. This orchestrates all apply phases in sequence:

  Phase 1: apply_blender_geometry — imports the FBX as the active viewport scene
  Phase 2: apply_blender_lights — creates typed Kanzi LightNode instances
  Phase 2.5: material rebind — swaps FBX-default materials for named PBR materials
  Phase 3: apply_blender_materials — creates PBR material instances with Blender values
  Phase 4: set_blender_shader_defines — sets KANZI_SHADER_NUM_* defines from light counts
  Phase 5: apply_blender_environment — imports HDRI as cubemaps, binds to scene
  Phase 6: apply_blender_background — creates an inside-out sky sphere with the background image
  Phase 7: apply_blender_camera — imports the active scene camera

STEP 2A — INDIVIDUAL PHASE CALLS (ADVANCED)
If you need fine-grained control, call each phase tool individually:
  - apply_blender_geometry(bundle_dir) — FBX import
  - apply_blender_lights(bundle_dir) — light creation
  - apply_blender_materials(bundle_dir) — material creation
  - set_blender_shader_defines(bundle_dir) — shader defines
  - apply_blender_environment(bundle_dir) — HDRI environment
  - apply_blender_background(bundle_dir) — sky sphere
  - apply_blender_camera(bundle_dir) — camera import

STEP 3 — MESH-MATERIAL REBINDING
After FBX import, mesh nodes reference FBX-default materials (e.g., "Material.005"). Phase 2.5 automatically swaps these for the named PBR materials created in Phase 3. If rebinding fails or materials were renamed, call `rebind_mesh_materials` manually:
  rebind_mesh_materials(prefab_name = "imported_prefab",
                        pbr_material_names = ["car_paint.001", "chrome"])

Name matching uses a 3-tier strategy: exact match → stripped suffix (_0, _1, _2, _Material, " (1)") → substring match.

STEP 4 — VERIFY
  - Check that lights appear in the scene tree under "Viewport 2D/Scene"
  - Check that PBR materials exist in the project's Material Library
  - Check that shader defines match light counts (KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS, etc.)
  - If the scene looks too dark, verify the HDRI environment is bound
  - If materials look flat, verify texture channels are enabled (see blender-material-mapping)

COMMON FAILURES
  Blender not found.            Ensure Blender is on PATH or set the blend_file_path to a valid .blend file.
  Export times out.              Large scenes with Cycles baking need more samples; try skip_hdri=true for faster iteration.
  Materials are grey/untextured. Texture files may not have exported; check the bundle directory for .png files. Verify KANZI_SHADER_USE_BASECOLOR_TEXTURE=1 on the material type.
  Lights missing.               Blender lights must be in the active scene layer; hidden lights are not exported.
  Meshes use wrong materials.   FBX import creates default materials; rebind_mesh_materials resolves this automatically in the orchestrated flow.
