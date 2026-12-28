---
title: Recipe — bootstrap project content
description: Systematic phase-by-phase plan for populating a newly opened Kanzi project with a 3D scene, materials, interactions, and a working render pipeline.
tags: [recipe, project, bootstrap, scene, setup, 3d, interaction, workflow]
source: [curated, plugin]
kanzi_version: 4.1.0-alpha2
---
Bootstrapping Project Content

WHEN TO USE
The user just opened an empty Kanzi project, or said something like "set up a 3D product viewer", "get this car model ready to show", or "start a dashboard from scratch". This recipe is a phase-by-phase checklist so you don't interleave unrelated work and lose track of where you are.

The plugin does not create Kanzi projects — the user opens or creates the `.kzproj` file. This recipe assumes the project is already open in Studio.

DEFAULT STRUCTURE
A fresh project usually ships with:
  - A Screen under `Screens` (or equivalent)
  - A RootPage under the Screen
  - A set of built-in material types available via `list_material_types`
  - At least one default render-pass prefab

Call `search_entities` or `list_properties(target_kind='node')` on the Screen and RootPage to see what's actually there before creating anything.

PHASE 1 — VERIFY STARTING STATE
  - Confirm the Screen, RootPage, and a viewable UI root exist.
  - Set Screen dimensions if needed: set_property(target_kind='node', ..., "Node2D.Width", 1920), ("Node2D.Height", 1080).
  - Check `list_material_types` so you know which material types are available before creating materials.

PHASE 2 — 3D SCENE INFRASTRUCTURE (skip for pure 2D projects)
  1. Create Viewport 2D under the UI hierarchy that will host the 3D view.
  2. Create Scene under the Viewport 2D.
  3. Create Camera and at least one Directional Light under the Scene.
  4. Set Viewport2D.Camera to the Camera node.
  5. Set starting transforms on Camera and Light (see the spatial-reasoning-guide entry for reasonable defaults).

PHASE 3 — CONTENT
Choose one:
  A. Import a 3D model (FBX / glTF).
     Call `query_knowledge(query="3D asset import")` first to get the current import workflow reference. The import flow is a guided workflow that creates Prefab + Mesh + Material resources and instantiates the model in the scene.

  B. Use built-in geometry.
     create_node(node_type="Model3D", ...) and set Node3D.MeshResource to a built-in Box / Sphere / Plane.

  C. 2D UI only.
     create_node for Image 2D, Text Block 2D, Button 2D, etc. Use Stack Layout 2D / Grid Layout 2D to organize.

PHASE 4 — MATERIALS
For built-in material types (PBR, Phong, Textured, Unlit, etc.):
  create_material — loads the built-in material type from the Asset Library.
  set_property(target_kind='resource') — sets colours, textures, and PBR factors on the material instance.
Avoid custom shaders unless no built-in type fits.

PHASE 5 — INTERACTION LOGIC
  1. Create custom property types with `create_property` (pass `type='bool'`, `'float'`, `'int'`, `'string'`, `'enum'`, or `'vector2d'`/`'vector3d'`/`'vector4d'`).
  2. Create state managers + state groups + states + transitions (see button-interaction-patterns and door-animation recipes).
  3. Wire bindings with `create_binding`.
  4. Wire triggers and actions for user input (see button-interaction-patterns).

PHASE 6 — RENDER PIPELINE
If the default pipeline already renders the scene correctly, don't touch it. Only build a custom pipeline (see render-pass-quickstart) when you need specific passes — shadows, post-processing, etc.

PHASE 7 — VERIFY AND SAVE
  1. Ask the user to check the Preview.
  2. `list_bindings` on key nodes to confirm bindings exist.
  3. `manage_node_component` on interactive nodes to confirm triggers and state managers are attached.
  4. Call `save_project` once the user confirms things look right.

SEQUENCING RULE
Don't interleave. Finish Phase 2's scene wiring before starting Phase 3's import. Finish Phase 4's materials before Phase 5's bindings. A half-wired phase becomes a debugging puzzle three phases later.

COMMON FAILURE MODES
  Scene is black.                    Check for a light source and that materials are assigned to the meshes.
  Import appears invisible.          Model is outside camera near/far range, or at a scale that puts it at the origin too small to see.
  Bindings silently do nothing.      Property names capitalized wrong, or source path doesn't resolve.
  Preview freezes after save.        Rare — restart Studio and report it to the user.
