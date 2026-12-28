---
title: 3D asset import reference
description: Workflow recipes and guidance for importing 3D assets (FBX/GLB) into Kanzi and placing them in a scene.
tags: [3d, fbx, glb, import, asset, prefab, placeholder, viewport, lighting]
source: [docs, plugin]
kanzi_version: 4.1.0-alpha2
---
Kanzi 3D Asset Import — Planning Reference

PURPOSE
This reference helps you plan and execute complete 3D asset workflows — not just importing
a file, but setting up a fully working scene. When a user asks to import a 3D model, your job
is to understand WHAT THEY WANT TO ACHIEVE and orchestrate the full workflow:
import → place → light → style → animate.

This reference covers 3D asset import only. Image/texture import is a separate workflow.

PLANNING APPROACH
Before importing, gather information to make smart decisions:

  1. What is the user's goal?
     - "Add a car to my dashboard" → import + place in existing scene + position
     - "Set up a 3D product viewer" → import + create scene + lights + camera + materials
     - "Import this character with walk animation" → import + wire animations + place
     - "Make this model look like chrome" → import + replace materials with PBR
     - "I exported this from Blender" → advise on settings (Z-up, scale) before import

  2. What does the current project look like?
     - Use get_selected_item or list_nodes to understand the existing scene structure
     - Is there already a Viewport 2D with a 3D scene? Import into it
     - Is the project empty? Need to create scene infrastructure first

  3. What import settings are needed?
     - Source tool determines coordinate system and scale (see IMPORT SETTINGS below)
     - If unknown, use align_up_vectors and scale 1.0 as safe defaults

  4. What post-import work is needed?
     - Almost always: instantiate the scene via Prefab Placeholder 3D
     - Often: adjust materials, add lighting
     - Sometimes: wire up animations, set up render pipeline

WORKFLOW RECIPES

  Recipe: "Import and place in existing Viewport 2D"
    1. import_3d_asset (file_path, import_scale, import_transform)
    2. search_entities to find the Viewport 2D node (do NOT guess paths)
    3. list_nodes on the Viewport 2D to see its current children
    4. Delete any existing 3D children (Scene, Prefab Placeholder 3D) under Viewport 2D
       using delete_node — old content must be removed before placing new content
    5. create_node: type "Prefab Placeholder 3D", parent = the Viewport 2D path
       (DIRECTLY under Viewport 2D, NOT under a Scene node)
    6. select_node on the new placeholder
    7. set_property(target_kind='node'): Node3DPrefabPlaceholderTemplate = <prefab name>
       (prefab name = file name without extension, e.g., "DamagedHelmet")

  Recipe: "Import and replace active scene"
    Same as above. "Replace" means: delete the existing 3D child from Viewport 2D,
    then create a new Prefab Placeholder 3D referencing the imported prefab.

  Recipe: "Import and set up from scratch"
    1. import_3d_asset
    2. create_node: Viewport 2D (if none exists) in the UI layout
    3. create_node: Prefab Placeholder 3D directly under the Viewport 2D
    4. select_node + set_property(target_kind='node'): Node3DPrefabPlaceholderTemplate = <prefab name>
    5. Optionally add lights to the imported scene if needed

  NEVER create a Scene node manually. The import creates the Scene inside the prefab
  template automatically. You only need a Prefab Placeholder 3D to display it.
  Use list_nodes (not get_property) to discover children of a node.

  Recipe: "Import and make it look great"
    1. import_3d_asset with place_in_scene=true
    2. upgrade_materials_to_pbr(prefab_name) — converts all Phong materials to PBR
    3. set_material_appearance for each material with an appropriate preset:
       - Match preset to material name/purpose (e.g., glass → glass, chrome → chrome)
       - When unsure, use matte_black or plastic_white as safe defaults
    Available presets: chrome, brushed_metal, gold, copper, glass, matte_black,
    car_paint_red, car_paint_blue, car_paint_white, rubber, plastic_white,
    plastic_black, wood, concrete, fabric

  Recipe: "Import with custom material override"
    1. import_3d_asset
    2. Inspect imported scene hierarchy (list_nodes on the scene prefab)
    3. query_knowledge(query="shader reference") to decide: built-in PBR or custom shader?
    4. create_material with appropriate type
    5. set_property(target_kind='resource'): configure material properties (color, metallic, roughness, etc.)
    6. For each Mesh Node: set_property(target_kind='node') to assign the new material

  Recipe: "Import with animation setup"
    1. import_3d_asset (animations imported as clips in Library)
    2. list_resources (category: "Animation Clips") to find imported animations
    3. create_resource: Timeline Sequence
    4. create_resource: Timeline Entry under the sequence, pointing to the animation clip
    5. set_property(target_kind='resource'): set playback mode (NORMAL, PING_PONG), repeat count
    6. create_node_component: Animation Player on the target node
    7. set_property(target_kind='node'): set Animation Player's Timeline to the Timeline Sequence

  Recipe: "Diagnose and fix import issues"
    1. list_imported_assets to find the source file and its settings
    2. list_nodes on the imported scene to inspect hierarchy
    3. Diagnose based on symptoms:
       - Model too large/small → reimport with corrected import_scale
       - Model rotated → reimport with import_transform: align_up_vectors
       - Materials wrong → replace with new Kanzi materials
       - Textures missing → advise user to use GLB or place textures alongside GLTF
    4. reimport_3d_asset if settings need to change

SUPPORTED FORMATS
  glTF 2.0 (.gltf, .glb)
    Meshes, PBR materials, animations, skins, morph targets.
    IMPORTANT: Always prefer .glb over .gltf for AI-assisted import.
    .gltf files reference external files (textures, .bin buffers) which may trigger
    interactive file-locate dialogs that the AI cannot handle.
    .glb is self-contained (all data in one file) and imports without dialogs.
    Best for: web-exported models, Blender exports, asset stores.

  COLLADA (.dae)
    Meshes, materials, animations, skins, morph targets.
    XML-based, widely supported but verbose.
    Best for: legacy pipelines, tools that don't support glTF.

  FBX (.fbx)
    Meshes, materials, animations, skins, morph targets, splines.
    Industry standard for game/film assets. Widest feature set.
    Note: requires FBXImporter.dll plugin — may not be available in all installations.
    Best for: assets from Maya, 3ds Max, Cinema 4D.

  Wavefront OBJ (.obj)
    Meshes only. No materials, no animations, no skins.
    Best for: simple static geometry.

FORMAT RECOMMENDATION
  - Default recommendation: glTF (.glb) — compact, modern, PBR materials
  - User mentions Maya/3ds Max: FBX is the native export
  - User mentions Blender: glTF is the native export (File > Export > glTF 2.0)
  - Mesh-only, no materials needed: OBJ is fine
  - Issues with one format: suggest trying another

IMPORT SETTINGS
  Import Scale (float, default: 1.0)
    Scale multiplier for all geometry.
    Common values:
      0.01  — source uses centimeters (3ds Max default)
      0.001 — source uses millimeters
      1.0   — source uses meters (Blender default) or matching units
    Rule of thumb: ask the user what tool they exported from.
      Blender → 1.0 (meters by default)
      3ds Max → 0.01 or ask (depends on System Unit Scale)
      Maya → 0.01 (centimeters by default)
      Unknown → try 1.0, if model is huge, suggest 0.01

  Import Transform (enum, default: none)
    Coordinate system transformation.
      none             — source matches Kanzi (Y-up, right-handed)
      align_up_vectors — auto-detect and align (RECOMMENDED when unsure)
      xzy, xz_y, x_zy — manual axis swaps (rarely needed)
    Rule of thumb:
      Blender (Z-up) → align_up_vectors
      3ds Max (Z-up) → align_up_vectors
      Maya (Y-up) → none
      Unknown → align_up_vectors

  Curve Tessellation Detail (int, default: 16)
    NURBS curve subdivision. Only for FBX with curves/splines.

WHAT IMPORT CREATES
  Library > Resource Files > 3D Assets
    Asset3DSourceFile — the source file reference with import settings.

  Library > Prefabs (Scene Library)
    Scene prefab with full node hierarchy:
      Scene > Group > Mesh Nodes, Light Nodes, Camera Nodes

  Library > Materials and Textures
    Extracted materials and textures.
    glTF → PBR materials. FBX/COLLADA → Phong-style materials.

  Library > Meshes
    Mesh resources referenced by Mesh Nodes.

  Library > Animations (if present)
    Animation clips targeting transform properties.

  Library > Splines (FBX only, if curves present)

INSTANTIATING AN IMPORTED SCENE
After import, a Node3DPrefabTemplate is created in the Prefab Library containing a Scene
with the imported node hierarchy. The prefab template has the same name as the imported file
(e.g., importing "DamagedHelmet.fbx" creates a prefab template named "DamagedHelmet").

CRITICAL CONSTRAINT: A Scene prefab can ONLY be placed DIRECTLY under a Viewport 2D —
NOT nested inside another Scene. Placing a Prefab Placeholder 3D referencing a Scene
inside another Scene will produce an error.

Correct approach to make the imported model visible:
  1. Find the Viewport 2D node (use search_entities — do NOT guess paths)
  2. list_nodes on the Viewport 2D to see its current children
  3. DELETE any existing Scene or Prefab Placeholder 3D children under the Viewport 2D
     using delete_node — a Viewport 2D can only display one 3D scene at a time,
     old content MUST be removed first or the new model will not be visible
  4. create_node: type "Prefab Placeholder 3D", parent = the Viewport 2D path
     (DIRECTLY under Viewport 2D, NOT under a Scene node)
  5. select_node on the new placeholder
  6. set_property(target_kind='node'): property_name = "Node3DPrefabPlaceholderTemplate",
     value = <prefab template name> (same as the imported file name without extension,
     e.g., "DamagedHelmet")

  IMPORTANT: The property for 3D placeholders is "Node3DPrefabPlaceholderTemplate"
  (NOT "Node2DPrefabPlaceholderTemplate" which is for 2D placeholders).

  If the Viewport 2D already has a Scene child, the placeholder replaces that scene
  as the content displayed by the Viewport 2D.

  After placement, adjust Node3D.RenderTransformation for positioning.

LIGHTING GUIDELINES
Imported 3D scenes often need lighting to look correct:
  - Directional Light: sun/key light. Set Direction property for angle.
  - Point Light: local light source. Set Range and Position.
  - Spot Light: focused beam. Set Direction, Range, Cone Angle.
Place lights as siblings or ancestors of the imported scene placeholder.
For PBR materials, at least one light is required for the model to be visible.

MATERIAL CONSIDERATIONS
  glTF imports → PBR materials (physically based). Usually look good with proper lighting.
  FBX/COLLADA imports → Phong materials. May need replacement for modern look.
  To upgrade materials:
    PREFERRED: Use upgrade_materials_to_pbr + set_material_appearance (reliable, deterministic).
    ADVANCED: For custom effects not covered by presets, use create_material_type_with_shaders.

COMMON ISSUES AND SOLUTIONS
  Model too large/small → scale mismatch. Reimport with corrected import_scale.
  Model rotated/on its side → coordinate mismatch. Reimport with align_up_vectors.
  Materials wrong/missing → replace with Kanzi materials (see MATERIAL CONSIDERATIONS).
  Textures missing or file-locate dialog appears → .gltf references external files
    that may not be found. Recommend the user re-export as .glb (self-contained).
  FBX not supported → FBXImporter.dll not installed. Export as glTF instead.
  Animations not playing → animations import as resources but need manual wiring
    (Timeline Sequence + Entry + Animation Player component).
