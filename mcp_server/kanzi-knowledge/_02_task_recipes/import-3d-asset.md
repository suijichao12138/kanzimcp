---
title: Recipe — import a 3D asset and show it in the scene
description: Guide the import of an FBX or glTF model, instantiate it, and make it visible in the scene.
tags: [recipe, 3d, import, fbx, gltf, glb, prefab, viewport, scene]
source: [docs, plugin]
kanzi_version: 4.1.0-alpha2
---
Import a 3D Asset

WHEN TO USE
The user dropped an FBX, glTF, or GLB file into Studio or asked "import this model and show it on the dashboard / in a product viewer / in my scene". This recipe is the end-to-end workflow from file to a visible object in the Preview.

STEP 0 — CALL `query_knowledge(query="3D asset import")` FIRST
`query_knowledge(query="3D asset import")` returns the current import workflow reference, including which file formats are supported, the available import options (coordinate system, scale, material handling), and guidance on post-import steps. The workflow evolves — do not write import code from memory; base every import on the current reference.

STEP 1 — UNDERSTAND THE GOAL
Before importing, ask or infer:
  - Where should the model appear? An existing scene, a new scene, or as a prefab for later use?
  - Is there already a viewport + scene + camera + light, or do you need to create them first? Check with `search_entities` and `list_properties(target_kind='node')` on likely parents.
  - What's the source DCC? Blender defaults differ from Maya or 3ds Max — coordinate system, unit scale, axis conventions vary.

STEP 2 — USE THE SMART IMPORT PATH
The plugin's import tool creates a Prefab that bundles the model's meshes and materials. The Prefab is then instantiated in the scene via a Prefab View 3D, which is a pattern that lets the user reuse the same imported asset in multiple places with a single source of truth.

The exact tool invocation and option names are in the `query_knowledge(query="3D asset import")` return value — use them verbatim rather than reconstructing from memory.

STEP 3 — PLACE THE PREFAB IN THE SCENE
After import, create a Prefab View 3D under the target Scene (or an Empty Node 3D child of the Scene) and point its `PrefabTemplate` property at the imported prefab.

  create_node(node_type = "Prefab View 3D",
              node_name = "CarInstance",
              parent_path = "<Scene path>")

  set_property(target_kind='node', node_path = "<scene path>/CarInstance",
                    property_name = "PrefabTemplate",
                    value     = "<imported prefab resource>")

STEP 4 — ADJUST TRANSFORM
Imported models frequently land at a scale, rotation, or position that doesn't match the expected framing:
  - Blender exports often need a -90 degree rotation around X to sit upright in Kanzi.
  - Unit scale mismatches (centimetres vs metres) put the model at 1% or 10000% of expected size.
  - Set `Node3D.LayoutTransformation` on the Prefab View or on an Empty Node 3D parent to correct.

See spatial-reasoning-guide for framing the camera around the newly placed model.

STEP 5 — MATERIALS
Imported materials land with whatever the import pipeline inferred. Common follow-ups:
  - If the model came in with legacy materials and you want PBR, create new PBR material instances via `create_material` (PhysicallyBased type) and assign them to meshes via `set_property` targeting each mesh's `Node3D.Material`.
  - If materials came in unlit or wrong, replace them via `set_property(target_kind='node')` on each mesh's `Node3D.Material` pointing to a new material — see fbx-naming-heuristics for bulk classification by mesh name.
  - If shader compilation errors appear after material changes (e.g., "undefined macro KANZI_SHADER_RECEIVE_SSR"), use `configure_material_type` to inspect current values on the material type, then `configure_material_type` to set missing macros to 0 (disabled). Common missing macros include KANZI_SHADER_RECEIVE_SSR, KANZI_SHADER_RECEIVE_SSAO, KANZI_SHADER_MORPH_TARGET_COUNT.

STEP 6 — LIGHTING
A PBR imported model will render incorrectly without a light source. At minimum, ensure one Directional Light exists in the Scene. For product rendering, an IBL environment on the Scene (`Scene.SceneEnvironmentTexture`) dramatically improves the result.

VERIFICATION CHECKLIST
  [ ] Prefab resource exists in the project's resource library.
  [ ] Prefab View 3D instance is present under a Scene that's referenced by a Viewport 2D.
  [ ] Camera is pointing at the model (spatial-reasoning-guide).
  [ ] At least one light exists in the scene.
  [ ] User confirms the Preview shows the model.

COMMON FAILURES
  Model is invisible.           Camera out of range, model at the origin too small to see, or material swallowing all light.
  Model appears on its side.    Import coordinate system — correct with -90° X rotation on the model root.
  Model is tiny or gigantic.    Unit scale — adjust Node3D.LayoutTransformation scale on the model root.
  Materials look wrong.         Legacy import fallback — see fbx-naming-heuristics; create new PBR instances via `create_material` and assign them to meshes via `set_property`.
  Preview is black after import. Usually no light or missing assignment; occasionally a render pass issue, see render-pass-quickstart.
