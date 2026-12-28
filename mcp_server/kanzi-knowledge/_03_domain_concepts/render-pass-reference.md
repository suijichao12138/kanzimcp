---
title: Render pass reference
description: Render pass types, properties, presets, and pipeline construction guide for Kanzi.
tags: [render-pass, pipeline, post-processing, blit, composite-target, rendering]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Kanzi Render Pass Reference for Render Pass Pipeline Construction

OVERVIEW
A render pass defines a single rendering operation (clear buffers, draw objects, blit textures, etc.).
A render pass prefab is a hierarchical collection of render passes stored in Library > Rendering > Render Pass Prefabs.
Kanzi executes render passes in each prefab from top to bottom as they appear in the hierarchy.
A Viewport 2D node references a single render pass prefab via its Render Pass Prefab property.

RENDER PASS TYPES
When creating a render pass prefab (resource_category="Render Passes"), use one of these resource_type values:

  Draw Objects Render Pass
    Renders 3D nodes using the default camera and lights from the nearest ancestor
    Gather Lights Render Pass. By default renders all nodes in the Scene, or only nodes
    provided by the nearest ancestor Node List Render Pass.

  Draw Objects With Material Render Pass
    Same as Draw Objects Render Pass but overrides all materials with a single specified material.
    Useful for shadow map generation, G-buffer passes, or wireframe rendering.

  Node List Render Pass
    Collects and filters a list of nodes using an Object Source + optional Filters.
    Child render passes (Draw Objects) only render the collected nodes.
    Use to separate opaque from transparent objects, or to render specific layers.

  Gather Lights Render Pass
    Collects Light nodes from the scene and provides them to descendant Draw Objects passes.
    Always place above Draw Objects passes in the hierarchy.

  Clear Render Pass
    Clears color, depth, and/or stencil buffers of the current render context.
    Place at the top of a composition target's children to initialize buffers.

  Composition Target Render Pass
    Renders itself and all descendant passes to one or more intermediate textures
    (up to 4 color targets + depth). Essential for render-to-texture and post-processing.
    Child passes see the composition target as their output.

  Blit Render Pass
    Draws a fullscreen quad using a specific material and up to 10 input textures.
    Used to display composition target results, apply post-processing, or composite layers.

  Pipeline State Render Pass
    Sets GPU state (depth testing, stencil, blend mode, culling) for its child passes.
    State is restored after all children execute.

  Group Render Pass
    A container that groups child render passes. No rendering of its own.
    Use when you need a single top-level pass that organizes multiple branches.
    (Internally this is the base "Kanzi.RenderPass" type.)

  Material Setup Render Pass
    Sets property values on a material so that all subsequent rendering with that material
    uses the overridden values. Useful for per-pass material parameter variation.

  Cubemap Render Pass
    Renders child passes to a cubemap texture (6 faces). Used for environment maps
    and reflections.

PROPERTY NAME FORMAT
  All render pass property names use the format "TypeName.PropertyName" (with a dot separator).
  For example: BlitRenderPass.Material, ClearRenderPass.ClearColor0, RenderPass.Enabled.
  Use this exact format with set_property(target_kind='resource') and get_property(target_kind='resource').

  When calling set_property(target_kind='resource') or get_property(target_kind='resource') on render passes:
  - Use resource_type="render pass prefab" for top-level prefabs
  - Use resource_type="render pass" for child render passes within a prefab
  - Use parent_resource_name to specify the parent prefab when targeting child passes
  - Do NOT use display names like "Clear Render Pass" as resource_type

COMMON PROPERTIES (all render pass types)
  RenderPass.Enabled               bool     - Enable/disable this pass
  RenderPass.Camera                Node3D   - Override camera for this pass and descendants
  RenderPass.InputViewportArea     Vector4D - Viewport area (x, y, width, height)
  RenderPass.UpdateRate            int      - Update frequency (1=every frame, 2=every 2nd, 0=once)
  RenderPass.UpdateOffset          int      - Frame offset for staggering updates

COMPOSITION TARGET RENDER PASS PROPERTIES
  Resolution:
    CompositionTargetRenderPass.Width                int      - Explicit width in pixels
    CompositionTargetRenderPass.Height               int      - Explicit height in pixels
    CompositionTargetRenderPass.ResolutionMultiplier int      - Scale resolution up (e.g. 2 = double)
    CompositionTargetRenderPass.ResolutionDivisor    int      - Scale resolution down (e.g. 2 = half)
  Color targets (up to 4 for MRT):
    CompositionTargetRenderPass.PixelFormat0         enum     - Color format for target 0
    CompositionTargetRenderPass.PixelFormat1         enum     - Color format for target 1
    CompositionTargetRenderPass.PixelFormat2         enum     - Color format for target 2
    CompositionTargetRenderPass.PixelFormat3         enum     - Color format for target 3
  Depth:
    CompositionTargetRenderPass.DepthTextureFormat   enum     - Creates depth as a texture (readable)
    CompositionTargetRenderPass.DepthRenderbufferFormat enum  - Creates depth as renderbuffer (faster)
    CompositionTargetRenderPass.DepthCompareFunction enum     - Depth comparison function
  Texture sampling:
    CompositionTargetRenderPass.FilterMode           enum     - Nearest or Linear
    CompositionTargetRenderPass.MipmapMode           enum     - Mipmap generation mode
    CompositionTargetRenderPass.AddressingMode       enum     - Clamp, Repeat, Mirror
    CompositionTargetRenderPass.MultisampleLevel     enum     - MSAA sample count
  Resolve:
    CompositionTargetRenderPass.ResolveImmediately   bool     - Resolve MSAA immediately
  External targets (for reusing existing render targets):
    CompositionTargetRenderPass.CompositionTarget0-3          - External render target references
    CompositionTargetRenderPass.DepthTarget                   - External depth target
  Result textures (outputs, bind from Blit Render Pass):
    CompositionTargetRenderPass.ResultTexture0-3              - Color output textures
    CompositionTargetRenderPass.ResultDepthTexture            - Depth output texture

CLEAR RENDER PASS PROPERTIES
  ClearRenderPass.ClearColor0      Color    - Clear color for target 0 (default: transparent black)
  ClearRenderPass.ClearColor1      Color    - Clear color for target 1
  ClearRenderPass.ClearColor2      Color    - Clear color for target 2
  ClearRenderPass.ClearColor3      Color    - Clear color for target 3
  ClearRenderPass.ClearDepth       float    - Depth clear value (default: 1.0)
  ClearRenderPass.ClearStencil     int      - Stencil clear value (default: 0)

DRAW OBJECTS RENDER PASS PROPERTIES
  DrawObjectsRenderPass.ObjectSource              ObjectSource - Filter which nodes to render
  DrawObjectsRenderPass.FrustumCullingEnabled     bool     - Enable frustum culling
  DrawObjectsRenderPass.CameraMatrix              Matrix4x4 - Override view matrix
  DrawObjectsRenderPass.ProjectionMatrix          Matrix4x4 - Override projection matrix
  DrawObjectsRenderPass.CameraPosition            Vector3D - Override camera position
  DrawObjectsRenderPass.ViewPosition              Vector4D - View position
  DrawObjectsRenderPass.Viewport                  Vector4D - Viewport rectangle
  DrawObjectsRenderPass.NearFarPlane              Vector2D - Near/far clip planes

BLIT RENDER PASS PROPERTIES
  BlitRenderPass.Material           Material - Material (shader) for the fullscreen quad
  BlitRenderPass.Texture0-9         Texture  - Up to 10 input texture slots
  BlitRenderPass.TextureCubemap     Cubemap  - Cubemap input texture

PREDEFINED RUNTIME MATERIALS (for Blit Render Pass)
  These materials are built into the Kanzi runtime and not visible in the project Library.
  To set them on BlitRenderPass.Material, use set_property(target_kind='resource') with the kzb:// URL as value:
    kzb://runtimeassets/Materials/DefaultBlitMaterial         - Standard 2D blit (passthrough)
    kzb://runtimeassets/Materials/DefaultCubemapBlitMaterial  - Cubemap blit

PIPELINE STATE RENDER PASS PROPERTIES
  PipelineStateRenderPass.BlendMode                    enum     - Alpha blending mode
  PipelineStateRenderPass.ColorWriteMode               enum     - Color channel write mask
  PipelineStateRenderPass.CullMode                     enum     - Front, Back, or None
  PipelineStateRenderPass.DepthTestFunction             enum     - Depth comparison (Less, LessEqual, etc.)
  PipelineStateRenderPass.DepthWriteEnabled            bool     - Write to depth buffer
  PipelineStateRenderPass.AlphaToCoverageEnabled       bool     - Alpha-to-coverage for MSAA
  PipelineStateRenderPass.StencilTestFunction           enum     - Stencil comparison function
  PipelineStateRenderPass.StencilFailOperation          enum     - On stencil test fail
  PipelineStateRenderPass.StencilPassDepthFailOperation enum     - On stencil pass + depth fail
  PipelineStateRenderPass.StencilPassDepthPassOperation enum     - On both pass
  PipelineStateRenderPass.StencilWriteEnabled          bool     - Write to stencil buffer
  PipelineStateRenderPass.StencilMask                  int      - Stencil bit mask
  PipelineStateRenderPass.StencilReferenceValue        int      - Reference value for stencil test
  PipelineStateRenderPass.Scissor                      Vector4D - Scissor rectangle
  PipelineStateRenderPass.ScissorMode                  enum     - Scissor test mode
  PipelineStateRenderPass.Viewport                     Vector4D - Viewport override
  PipelineStateRenderPass.ViewportMode                 enum     - Viewport mode
  PipelineStateRenderPass.PolygonDepthOffset            Vector2D - Polygon depth offset (factor, units)

CUBEMAP RENDER PASS PROPERTIES
  CubeMapRenderPass.Resolution           int      - Cubemap face resolution in pixels
  CubeMapRenderPass.PixelFormat          enum     - Color format
  CubeMapRenderPass.DepthFormat          enum     - Depth texture format
  CubeMapRenderPass.DepthRenderbufferFormat enum  - Depth renderbuffer format
  CubeMapRenderPass.DepthCompareFunction enum     - Depth comparison
  CubeMapRenderPass.FilterMode           enum     - Texture filter mode
  CubeMapRenderPass.MipmapMode           enum     - Mipmap generation
  CubeMapRenderPass.FaceUpdateRate       int      - How many faces to update per frame
  CubeMapRenderPass.OverrideCamera       Node3D   - Override the camera node
  CubeMapRenderPass.ResolveImmediately   bool     - Resolve MSAA immediately
  CubeMapRenderPass.CompositionTarget             - External render target
  CubeMapRenderPass.DepthTarget                   - External depth target
  CubeMapRenderPass.ResultTexture                 - Output cubemap texture
  CubeMapRenderPass.ResultDepthTexture            - Output depth texture

MATERIAL SETUP RENDER PASS PROPERTIES
  MaterialSetupRenderPass.Material  Material - The material whose properties to override

NODE LIST RENDER PASS PROPERTIES
  NodeListRenderPass.Filter         ObjectSource - Object source + filters for node collection

OBJECT SOURCES AND TAG FILTERS
  Object Sources control which nodes a Draw Objects Render Pass renders.
  Use the create_tag_filter tool to create Tag Filter Object Sources:
    create_tag_filter(name="Opaque Filter", exclude_tags=["Transparent"])
    create_tag_filter(name="Transparent Filter", include_tags=["Transparent"])
  Then assign to a Draw Objects pass via set_property(target_kind='resource'):
    set_property(target_kind='resource', resource_name="Draw Opaque", resource_type="render pass",
      property_name="DrawObjectsRenderPass.ObjectSource", value="Opaque Filter",
      parent_resource_name="MyPipeline")

RENDER PASS PRESETS
Kanzi Studio provides these built-in presets (available when creating render pass prefabs):

  Default Render Pass
    Standard opaque + transparent rendering pipeline:
      Group Render Pass
        Clear Render Pass (depth only)
        Gather Lights Render Pass
          Draw Objects Render Pass "Draw Objects Opaque" (Object Source: exclude Transparent tag)
          Draw Objects Render Pass "Draw Objects Transparent" (Object Source: Transparent tag only)

  Compose and Blit Pass
    Render to texture, then blit to screen:
      Composition Target Render Pass
        Clear Render Pass
        Gather Lights Render Pass
          Draw Objects Render Pass
      Blit Render Pass (Material: kzb://runtimeassets/Materials/DefaultBlitMaterial, Texture0: bound to composition target result)

  Render to Texture Pass
    Render to an existing Render Target Texture:
      Composition Target Render Pass (CompositionTarget0 set to a Render Target Texture)
        Clear Render Pass
        Gather Lights Render Pass
          Draw Objects Render Pass

  Image-Based Lighting Filter Pass
    Generates environment ambient and reflection cubemaps for PBR lighting.
    Contains specialized kernel and filter passes for irradiance/reflection computation.

BINDING PATHS WITHIN RENDER PASS HIERARCHIES
Bindings between render passes use relative paths. The path is relative to the render pass
that owns the binding (the target), NOT relative to the prefab.

  ../ = parent render pass (one level up)
  ../../ = grandparent (two levels up)
  ../SiblingName = a sibling render pass (up to parent, then down to named child)

Key rules:
  - When Blit is a CHILD of Composition Target (same prefab root):
    Blit's parent IS the Composition Target, so use:
      {@../CompositionTargetRenderPass.ResultTexture0}

  - When Blit is a SIBLING of Composition Target (e.g., under a Group):
    Both are children of Group, so from Blit navigate to the sibling:
      {@../Composition Target/CompositionTargetRenderPass.ResultTexture0}
    where "Composition Target" is the NAME of the sibling render pass.

  - Do NOT use the prefab name in binding paths. Binding paths navigate the render pass
    tree (children of the root render pass), not the Library.

  - The property type prefix (e.g., "CompositionTargetRenderPass.") is always required
    before the property name in binding expressions.

BUILDING A RENDER PASS PIPELINE
Step 1: Create a render pass prefab (resource_category="Render Passes")
Step 2: Add child render passes within the prefab (parent_resource_name="PrefabName")
Step 3: Create tag filters if needed (create_tag_filter with include_tags/exclude_tags)
Step 4: Set properties on each render pass (set_property(target_kind='resource') with resource_type="render pass")
         and assign tag filters to Draw Objects passes (DrawObjectsRenderPass.ObjectSource)
Step 5: Create bindings between passes (create_binding) — e.g., bind Blit Render Pass
         Texture0 to the Composition Target's ResultTexture0
Step 6: Assign the prefab to a Viewport 2D node's Render Pass Prefab property

EFFICIENCY TIPS
- Create all render passes in the hierarchy FIRST, then set all properties in a batch.
  Do not interleave creation and property setting — it wastes agentic loop iterations.
- Create tag filters in parallel with render pass creation (they are independent).
- When setting properties on child render passes, use resource_type="render pass" and
  parent_resource_name="PrefabName". The system searches children recursively.
- Do NOT retry a tool call that already succeeded. Check the log before retrying.

EXAMPLE: Post-Processing Effect (Composition Target as root)
  Hierarchy:
    MyPostProcess (Composition Target Render Pass) ← prefab root
      Clear (Clear Render Pass)
      Gather Lights (Gather Lights Render Pass)
        Draw Objects (Draw Objects Render Pass)
      Blit (Blit Render Pass)

  Steps:
  Create render pass prefab "MyPostProcess" of type "Composition Target Render Pass"
  Add child: Clear Render Pass (parent_resource_name="MyPostProcess")
  Add child: Gather Lights Render Pass (parent_resource_name="MyPostProcess")
  Add child: Draw Objects Render Pass (parent_resource_name="Gather Lights")
  Add child: Blit Render Pass (parent_resource_name="MyPostProcess")
  Set Blit's BlitRenderPassMaterial to "kzb://runtimeassets/Materials/DefaultBlitMaterial" for passthrough
    (or a custom post-processing material for effects like blur, grayscale, etc.)
  Bind Blit Texture0 to the Composition Target's result:
    source: {@../CompositionTargetRenderPass.ResultTexture0}
    (../ goes up from Blit to its parent — which IS the Composition Target root)

EXAMPLE: Compose and Blit (Group as root, Composition Target as child)
  Hierarchy:
    MyPipeline (Group Render Pass) ← prefab root
      Composition Target (Composition Target Render Pass)
        Clear (Clear Render Pass)
        Gather Lights (Gather Lights Render Pass)
          Draw Objects (Draw Objects Render Pass)
      Blit (Blit Render Pass)

  Bind Blit Texture0 to the Composition Target's result:
    source: {@../Composition Target/CompositionTargetRenderPass.ResultTexture0}
    (../ goes up from Blit to Group, then down to sibling "Composition Target")

EXAMPLE: Stencil Masking
  Hierarchy:
    Stencil Render Pass (Group Render Pass)
      Clear (Clear Render Pass)
        ClearRenderPass.ClearStencil = 0
      Stencil Write (Pipeline State Render Pass)
        PipelineStateRenderPass.ColorWriteMode = None
        PipelineStateRenderPass.StencilTestFunction = Always
        PipelineStateRenderPass.StencilReferenceValue = 1
        PipelineStateRenderPass.StencilPassDepthPassOperation = Replace
        PipelineStateRenderPass.StencilWriteEnabled = true
        Draw Stencil (Draw Objects Render Pass)
      Stencil Test (Pipeline State Render Pass)
        PipelineStateRenderPass.StencilTestFunction = Equal
        PipelineStateRenderPass.StencilReferenceValue = 1
        Gather Lights (Gather Lights Render Pass)
          Draw Content (Draw Objects Render Pass)

  Tag filter setup:
  create_tag_filter(name="Stencil Geometry", include_tags=["Stencil"])
  create_tag_filter(name="Scene Content", exclude_tags=["Stencil"])
  set_property(target_kind='resource', resource_name="Draw Stencil", resource_type="render pass", property_name="DrawObjectsRenderPass.ObjectSource", value="Stencil Geometry")
  set_property(target_kind='resource', resource_name="Draw Content", resource_type="render pass", property_name="DrawObjectsRenderPass.ObjectSource", value="Scene Content")

EXAMPLE: Bloom Effect (separable Gaussian blur)
  Hierarchy:
    Bloom (Group Render Pass)
      Render Scene (Composition Target Render Pass)
        CompositionTargetRenderPass.MultisampleLevel = 4 (anti-aliasing)
        Clear (Clear Render Pass)
        Gather Lights (Gather Lights Render Pass)
          Draw Objects (Draw Objects Render Pass)
      Show Scene (Blit Render Pass)
        BlitRenderPass.Material = kzb://runtimeassets/Materials/DefaultBlitMaterial
        BlitRenderPass.Texture0 = bind to {@../Render Scene/CompositionTargetRenderPass.ResultTexture0}
      Bloom Threshold (Composition Target Render Pass)
        Blit Threshold (Blit Render Pass)
          BlitRenderPass.Material = BloomThresholdMaterial (custom: maps colors <= threshold to 0)
          BlitRenderPass.Texture0 = bind to {@../../Render Scene/CompositionTargetRenderPass.ResultTexture0}
      Horizontal Bloom (Composition Target Render Pass)
        CompositionTargetRenderPass.ResolutionDivisor = 2 (half-resolution for performance)
        Blit Horizontal (Blit Render Pass)
          BlitRenderPass.Material = GaussianBlurMaterial (custom: separable blur kernel)
          BlitRenderPass.Texture0 = bind to {@../../Bloom Threshold/CompositionTargetRenderPass.ResultTexture0}
          Set BlurDirection = (1.0, 0.0), BlurRadius = 2
      Vertical Bloom (Composition Target Render Pass)
        Blit Vertical (Blit Render Pass)
          BlitRenderPass.Material = GaussianBlurMaterial
          BlitRenderPass.Texture0 = bind to {@../../Horizontal Bloom/CompositionTargetRenderPass.ResultTexture0}
          Set BlurDirection = (0.0, 0.5), BlurRadius = 2
      Show Bloom (Blit Render Pass)
        BlitRenderPass.Material = BlitBloomMaterial (custom: additive blending)
        BlitRenderPass.Texture0 = bind to {@../Vertical Bloom/CompositionTargetRenderPass.ResultTexture0}

  Note: Bloom requires custom materials (threshold, blur, combine). Use query_knowledge(query="shader reference") + create_material_type_with_shaders.
  The separable blur (horizontal then vertical) is much cheaper than a 2D kernel.
  Using ResolutionDivisor=2 on blur passes further reduces cost with minimal quality loss.

EXAMPLE: Cubemap Reflections
  Hierarchy:
    Reflections (Group Render Pass)
      Default rendering passes (Clear, Gather Lights, Draw Objects for main scene)
      Cubemap (Cubemap Render Pass)
        CubeMapRenderPass.Resolution = 256 (or desired cubemap face size)
        CubeMapRenderPass.CompositionTarget = (Cubemap Render Target Texture)
        CubeMapRenderPass.OverrideCamera = (Camera at center of reflective object)
        CubeMapRenderPass.FaceUpdateRate = 1 (faces per frame; 6=all at once, 1=one per frame)
        Clear (Clear Render Pass)
        Gather Lights (Gather Lights Render Pass)
          Draw Environment (Draw Objects Render Pass)

  Setup: Create a Cubemap Render Target Texture, assign it to the Cubemap Render Pass's
  CompositionTarget, and set it as the TextureCube property on reflective materials.
  Use material types that support reflections (e.g., enable KANZI_SHADER_USE_REFLECTION_CUBE = 1).
  Tag filter setup:
  create_tag_filter(name="Environment Only", include_tags=["Environment"])
  set_property(target_kind='resource', resource_name="Draw Environment", resource_type="render pass", property_name="DrawObjectsRenderPass.ObjectSource", value="Environment Only")

EXAMPLE: Decals (depth-offset overlay)
  Hierarchy:
    Decals (Group Render Pass)
      Clear (Clear Render Pass)
      Gather Lights (Gather Lights Render Pass)
        Draw Base (Draw Objects Render Pass)
          DrawObjectsRenderPass.ObjectSource = (base geometry, excludes decals)
      Decal Layer (Pipeline State Render Pass)
        PipelineStateRenderPass.PolygonDepthOffset = (-1.0, -1.0) (negative = closer to camera)
        Draw Decals (Draw Objects Render Pass)

  Decals use a negative polygon depth offset to render slightly in front of the base surface,
  avoiding z-fighting without moving geometry.
  Tag filter setup:
  create_tag_filter(name="Base Geometry", exclude_tags=["Decal"])
  create_tag_filter(name="Decal Geometry", include_tags=["Decal"])
  set_property(target_kind='resource'): Draw Base → DrawObjectsRenderPass.ObjectSource = "Base Geometry"
  set_property(target_kind='resource'): Draw Decals → DrawObjectsRenderPass.ObjectSource = "Decal Geometry"

EXAMPLE: Default Render Pass (opaque + transparent separation)
  Hierarchy:
    Default (Group Render Pass)
      Clear (Clear Render Pass)
        ClearRenderPass.ClearDepth = 1.0
      Gather Lights (Gather Lights Render Pass)
        Draw Opaque (Draw Objects Render Pass)
        Draw Transparent (Draw Objects Render Pass)

  This is the standard rendering pattern: opaque objects first (with depth write),
  then transparent objects (sorted back-to-front).
  Tag filter setup:
  create_tag_filter(name="Opaque Filter", exclude_tags=["Transparent"])
  create_tag_filter(name="Transparent Filter", include_tags=["Transparent"])
  set_property(target_kind='resource'): Draw Opaque → DrawObjectsRenderPass.ObjectSource = "Opaque Filter"
  set_property(target_kind='resource'): Draw Transparent → DrawObjectsRenderPass.ObjectSource = "Transparent Filter"

MULTI-RENDER TARGET (MRT)
  Use Composition Target Render Pass with multiple PixelFormat properties:
  - Set PixelFormat0 for the first color target
  - Set PixelFormat1 for the second, etc. (up to 4)
  Fragment shaders must output to separate locations:
    layout(location = 0) out mediump vec4 outColor0;
    layout(location = 1) out mediump vec4 outColor1;
  Access results via ResultTexture0, ResultTexture1, etc.

BEST PRACTICES
- Always include a Clear Render Pass as the first child of a Composition Target to initialize buffers.
- Place Gather Lights Render Pass above Draw Objects passes so lighting data is available.
- Use RenderPass.UpdateRate to reduce cost: set to 0 for static content (renders once), or to
  2/4 to update every Nth frame.
- Use RenderPass.UpdateOffset to stagger multiple composition targets across different frames.
- Use ResolutionDivisor on Composition Target for cheaper blur/bloom passes (e.g., divisor=2 for half-res).
- Keep pipeline depth shallow. Deep nesting of composition targets multiplies GPU memory usage.
- For post-processing chains, each stage needs its own Composition Target + Blit pair.
- Use Pipeline State Render Pass to isolate GPU state changes rather than relying on material settings.
- When using MRT, ensure fragment shader output count matches the number of set PixelFormat properties.
- Prefer the "Default Render Pass" pattern for standard scenes; customize only when needed.
- Use create_tag_filter to create Object Sources for node filtering (opaque/transparent, stencil,
  decals). Assign them to Draw Objects passes via DrawObjectsRenderPass.ObjectSource.
