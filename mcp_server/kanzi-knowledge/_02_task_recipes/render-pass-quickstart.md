---
title: Recipe — build a minimal render pass pipeline
description: Establish a working render pipeline (clear, lighting collection, draw objects) for a new viewport and validate it.
tags: [recipe, render-pass, pipeline, viewport, quickstart]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Minimal Render Pass Pipeline

WHEN TO USE
A new viewport or scene is showing black, grey, or nothing, and you need a known-good starting pipeline before layering post-processing, shadows, or reflections on top.

PREREQUISITES
  - A Viewport 2D with a Scene, Camera, and at least one visible 3D object already exist.
  - The camera is pointed at the scene and close enough for the object to be in view (see the spatial-reasoning-guide entry).
  - The Viewport 2D is inside a Page or other UI hierarchy that gets rendered.

BEFORE WRITING ANYTHING
Call `query_knowledge(query="render pass reference")` first. It returns the reference catalogue of available render-pass types, their properties, and the standard construction patterns for Kanzi 4.x. Do not write render-pass class names from memory — confirm them against the returned list. This entry intentionally does not hardcode class names so it can't go stale when the catalogue updates.

FIVE-STEP PIPELINE
  1. Create a new render-pass prefab (root pass).
  2. Add a clear pass as the first child — clears the framebuffer before drawing.
  3. Add a lighting-collection pass that gathers the scene's lights for the draw pass to consume.
  4. Add a draw-objects pass that renders the scene's 3D objects.
  5. Assign the new render-pass prefab to the Viewport 2D's `Viewport2D.RenderPassPrefab` property.

After assignment, ask the user to refresh Studio's preview.

VALIDATION
Step through these before adding more passes.

  Viewport sees the render pass.
    Check Viewport2D.RenderPassPrefab is set (get_property(target_kind='node') on the viewport).

  Render pass sees the scene and camera.
    The draw-objects pass usually reads the scene and camera from the viewport; confirm the viewport is wired to the right Scene and Camera.

  Camera is in range.
    Camera.ZNear and Camera.ZFar bracket the scene extent. If objects are rendered only in a narrow slab, widen the range.

EXTENDING
Once the three-pass base is stable, add passes in this order — each is optional:

  1. Anti-aliasing (MSAA or FXAA)
  2. Shadows
  3. Reflections / environment
  4. Post-processing (tone mapping, bloom)

Add one at a time, verify, then move on. Resist the urge to assemble a complete pipeline from memory; the chance of a mis-ordered child or a wrong property is high enough that debugging a five-layer pipeline without intermediate checkpoints rarely saves time.

COMMON FAILURES
  Preview is black.
    Either no draw pass ran, or the camera is pointing the wrong way. Verify clear pass is present first (to rule out stale frame contents), then check camera framing.

  Preview shows only the clear colour.
    The draw pass isn't rendering the scene — the scene is empty at draw time, the draw pass is misconfigured, or the objects are outside the camera's near/far range.

  Assigning the render pass does nothing.
    The viewport didn't pick up the change. Ask the user to refresh the preview. If that doesn't help, check that the assignment was to the right viewport (the project may have multiple) and the property set against `Viewport2D.RenderPassPrefab` (the render-pass-reference entry has the exact name).

RELATED ENTRIES
  render-pass-reference         — render-pass types and properties (retrieved via query_knowledge)
  spatial-reasoning-guide        — camera framing when the problem is "camera isn't looking at anything"
