---
title: Directional shadow map — how it works in Kanzi, and how to reason your way to one
description: The mental model for casting shadows from one directional light onto PBR objects, plus the non-derivable Kanzi specifics (enum values, render-pass structure, bindings) to look up and apply. Reason from the model and the ACTUAL project; do not follow a fixed script.
tags: [recipe, shadow, shadow-map, directional-light, pbr, render-pass, preprocessor, shadow-camera, object-source]
source: [plugin, curated]
kanzi_version: "4.1.0"
ignore_refs: [proj, view]
---
Directional Shadow Map — Single Directional Light onto PBR Objects

HOW TO USE THIS ENTRY
This is a mental model plus a reference, NOT a script to replay. The paths, names, and even
the existing render pipeline differ between projects. So: understand the model, INSPECT the
actual project, map the model onto what you find, and build/extend from there. The enum values
and the render-pass shapes below are the parts you genuinely cannot derive — look them up here
and apply them; reason out everything else.

THE MENTAL MODEL (understand this first — everything else follows from it)
A shadow map answers one question per pixel: "is this point hidden from the light?" Kanzi
answers it the standard way, so reason about the data flow, not a checklist:

  1. Render the scene's DEPTH from the light's point of view into a texture (the "shadow map").
     A directional light has parallel rays, so its viewpoint is an ORTHOGRAPHIC camera — a
     dedicated one, sized to cover the area you want shadowed. (This is why shadow setup needs a
     camera that is NOT the scene camera, and why it is orthographic, not perspective.)
  2. Only the shadow-CASTERS should go into that depth render. You select them by tagging the
     meshes and pointing the shadow render pass at an object source that filters by that tag.
  3. When shading each lit pixel of a RECEIVING material, the shader compares the pixel's
     distance-from-light against the stored depth. If something nearer was recorded, the pixel
     is in shadow. So the receiving material needs (a) its shadow-receiving shader path turned
     on (a preprocessor flag), and (b) two inputs fed in by bindings: the shadow-map texture and
     the light's view-projection matrix (to project the pixel into the light's space).
  4. All of this is a RENDER-PASS PIPELINE wired into the viewport: a pass that draws the depth,
     the normal scene pass that reads it, and the bindings connecting them.

If you keep this flow in mind, each concrete step has a reason, and you can debug it by asking
"which link in the chain is missing?" — instead of hoping a fixed sequence works.

REASON ABOUT THE ACTUAL PROJECT BEFORE BUILDING
Do not assume the paths or the pipeline. Inspect, then plan against what is really there:
  - What render pass prefab does the viewport currently use? Read it to understand the shape
    you need (get_property Viewport2D.RenderPassPrefab; then inspect that prefab's structure).
  - CRITICAL — do NOT build inside "<Preview Scene Render Pass>". That prefab (and every pass
    named "<Preview Scene ... Render Pass>") is Kanzi's BUILT-IN, read-only preview pipeline.
    Angle-bracket names are system resources: passes you create under it, or properties/bindings
    you set on it, do NOT survive and never drive the real viewport — the tools will block these
    mutations. Instead create your OWN Render Pass Prefab (e.g. under "Render Pass Prefabs"),
    build the whole shadow pipeline under THAT, and finally set Viewport2D.RenderPassPrefab to
    your prefab. You are modelling a new pipeline after the preview's shape, not editing the preview.
  - Where are the meshes and the directional light actually located? Use the real node paths.
  - Which material type do the meshes use, and does it support directional shadows? Inspect it
    (configure_material_type action="list") rather than assuming.
  - Then write a short submit_plan mapping the four model pieces onto this project, and build
    incrementally — verifying each link before moving on.

TWO IMPLEMENTATION PATHS — know which the tools can build
  - Render-pass pipeline (what this entry describes): buildable with the plugin tools.
  - Prism render graph ("Generate Shadow Map" node): create_resource exposes NO Prism graph
    types, so you CANNOT build that path. If the project's pipeline is a Prism graph, say so and
    treat it as a TOOL GAP — do not fake success.

THE PIECES, THE REASON, AND THE NON-DERIVABLE SPECIFICS TO LOOK UP

  Piece 1 — Receiving material turns on its shadow path.
    Reason: the shader needs the shadow-receiving variant compiled in.
    Specific (not guessable — only this key works; KANZI_SHADER_RECEIVE_SHADOWS /
    KANZI_SHADER_USE_SHADOWS are inert): set the preprocessor key
    KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW = 1 on the material TYPE
    (configure_material_type action="set"). The material INSTANCE later reads the map via a
    binding (Piece 4): DirectionalShadowMap = {##RenderPass/DirectionalShadowMap}, where
    ##RenderPass resolves to the pass drawing that material.

  Piece 2 — Select the casters.
    Reason: the depth pass must render only the casters; a tag alone is inert without a source
    that filters on it.
    Build: tag the caster meshes (manage_tags action="assign"), then create a tag-filter object
    source with create_tag_filter (NOT a generic create_resource object source).

  Piece 3 — The light's depth viewpoint: a dedicated orthographic camera.
    Reason: directional light = parallel rays = orthographic projection; the camera's frustum is
    the shadowed volume. The single most common mistake is putting these camera properties on
    the LIGHT node — they belong on a SEPARATE camera. Create the light, a pivot, and a camera
    under the pivot; set Camera.ProjectionType ORTHOGRAPHIC and size it (OrthogonalPlaneHeight,
    ZNear, ZFar) to cover the casters + receivers. Register the camera as a node-alias in the
    Screen resource dictionary so #ShadowCamera resolves. Aim the pivot along the light
    direction; if shadows are missing or clipped, this camera's framing is the first suspect.

  Piece 4 — The render-pass pipeline + bindings (the hard part; the shapes below are the
    non-derivable reference). Build with create_resource (resource_category="Render Passes")
    and set properties with set_property (target_kind="resource", resource_type="render pass").
    Build this in your OWN new render pass prefab (NOT under "<Preview Scene Render Pass>", the
    read-only built-in preview — mutations there are blocked). The structure that works:

      <Render Pass Prefab>
        Draw ShadowMap (Composition Target Render Pass)   // writes depth to a texture
            CompositionTargetRenderPass.ResultDepthTexture = generated depth texture
            CompositionTargetRenderPass.Width  = 4096
            CompositionTargetRenderPass.Height = 4096
            CompositionTargetRenderPass.DepthTextureFormat   = 48   // exact enum — look up, don't guess
            CompositionTargetRenderPass.DepthCompareFunction = 3    // enables HW PCF compare
          Clear (Clear Render Pass)
          Pipeline State (Pipeline State Render Pass)              // the layer most often missed
              PipelineStateRenderPass.CullMode          = FRONT    // peter-panning fix
              PipelineStateRenderPass.DepthTestFunction = LESS_OR_EQUAL
              PipelineStateRenderPass.DepthWriteEnabled = true
            Draw Project Objects (Draw Objects Render Pass)
                RenderPass.Camera = #ShadowCamera                  // the orthographic camera
                DrawObjectsRenderPass.ObjectSource = <your tag filter>   // casters only
                DrawObjectsRenderPass.FrustumCullingEnabled = true
        Scene (Composition Target Render Pass)                    // the normal lit scene
          Clear (Clear Render Pass)
          Gather Lights (Gather Lights Render Pass)
            Draw Objects (Draw Objects Render Pass)               // draws everything; reads the map
                DrawObjectsRenderPass.ObjectSource = Root Object Source
                // + the two bindings below
        Blit (Blit Render Pass)                                   // present to screen
            BlitRenderPass.Material = kzb://runtimeassets/Materials/DefaultBlitMaterial

    Why these exact enums (48, 3, FRONT): they pin the depth format, the hardware depth-compare,
    and front-face culling that removes self-shadow acne. They are Kanzi internals, not graphics
    first principles — query_knowledge("render pass reference") if you need to confirm them, and
    do NOT substitute values that "look right".

    The bindings that connect the map to the receivers (on the Scene/Gather Lights/Draw Objects
    pass), with create_binding (target_kind="resource", resource_type="render pass"):
      - DirectionalLightViewProjection = proj * view taken from the shadow Draw pass's
        ProjectionMatrix and CameraMatrix. This is a MULTI-SOURCE expression; create_binding
        forwards a single expression string, so this may be a TOOL GAP — if it cannot be
        expressed, say so plainly rather than claim shadows work.
      - DirectionalShadowMap = {@../../../Draw ShadowMap/CompositionTargetRenderPass.ResultDepthTexture}
      - Present: on the Blit pass, BlitRenderPass.Texture0 =
        {@../Scene/CompositionTargetRenderPass.ResultTexture0}
      - On the material instance: DirectionalShadowMap = {##RenderPass/DirectionalShadowMap}

  Finally — wire it in: set Viewport2D.RenderPassPrefab to your shadow prefab, and tune the
  light (DirectionalShadowBias, DirectionalShadowSoftness) to taste.

DEBUG BY WALKING THE CHAIN (these are reasoning aids, not a checklist to tick)
  No shadow? Ask which link is broken, in order: material type flag set? casters tagged AND a
  tag-filter source built? shadow camera orthographic, framing the scene, registered as
  #ShadowCamera? shadow pass writing depth with the right format/compare? both bindings present
  on the scene draw pass? viewport using the shadow prefab? Acne or peter-panning usually means
  CullMode FRONT missing or bias mis-tuned, not a structural error.

HONESTY (this matters more than a green tool result)
Structural checks (the property is set, the binding exists) CANNOT confirm a shadow is visibly
rendering. The exact enums and the multi-source matrix binding are the failure-prone parts. So
verify the actual pixels — capture/verify the viewport, or ask the user to confirm a shadow
appears — and if a piece could not be built (e.g. the multi-source binding, or a Prism graph),
say exactly which link is missing. Never report success on tool calls alone.

Related references to pull when you need the specifics:
  query_knowledge: render-pass-reference
  query_knowledge: preprocessor-definitions-reference
  query_knowledge: tag-management-reference
