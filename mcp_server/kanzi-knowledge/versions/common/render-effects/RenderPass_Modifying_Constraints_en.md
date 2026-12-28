# RenderPass Modifying Constraints

## Purpose

This document defines the constraints that an AI agent must follow when modifying effects in `07_render_effects`. It is used together with the overview in `00_effects_cookbook_base.md` and specific effect recipes. The goal is to make the agent handle MRT, FBO, Clear, material outputs, Binding, input/output pass order, and Prefab connections as a complete data chain when building or modifying Kanzi RenderPass structures, instead of changing only a single node.

Core principle:

```text
effect goal
  -> required buffers
  -> producer pass
  -> CompositionTarget output
  -> consumer pass / material
  -> filter pass
  -> merge / final output
  -> validation
```

Whenever a render effect is added or modified, the agent must write out the data flow before modifying nodes. After any buffer is created, the agent must be able to answer:

- Who produces it.
- Which `CompositionTargetRenderPass.ResultTextureN` or `ResultDepthTexture` it is produced into.
- Which `BlitRenderPass`, `DrawObjectsRenderPass`, or object material consumes it.
- Which target node the binding expression is resolved relative to.
- Whether it finally enters a merge/output pass.

## Terminology: Node Tree vs RenderPass Tree

The agent must first distinguish whether the user is referring to a Node Tree node or a RenderPass Tree node. In Kanzi, these two types of nodes belong to different semantic spaces and must not be mixed.

### Node Tree / Scene Graph

When the user says the following terms, they should by default refer to actual content nodes under `Scene` / Node Tree, not pass nodes inside a RenderPass Prefab:

```text
scene node
object node
target object node
all objects
model
mesh
Model3D
Node3D
Prefab
Prefab View 2D/3D
actual rendered object
a car, ground, glass, screen, or UI node
```

These are usually `Node3D`, `Model3D`, `Light`, `Camera`, `PrefabView3D`, 2D/3D UI nodes, or their parent/child nodes under `Scene`. MCP/official documentation confirms that `Scene` is a 3D node and also the root of other 3D nodes; `Model3D` is a Node used for rendering mesh.

Modifications to Node Tree nodes include:

- Setting tags on object nodes or their parent nodes.
- Modifying `Model3D.Material` or the material used by an object.
- Setting object-level parameters such as strength, roughness, mask, or effect participation switch.
- Adjusting actual content nodes inside a prefab instance / Prefab View.
- Checking whether an object will be selected by a `DrawObjectsRenderPass.ObjectSource`.

### RenderPass Tree / RenderPass Prefab

When the user explicitly says the following terms, they should by default refer to RenderPass Tree nodes under `Library > Rendering > Render Pass Prefabs`:

```text
pass
pass node
render pass
RenderPass
Composition Target
Clear
Gather Lights
Draw Objects pass
Blit pass
Pipeline State pass
RenderPass Prefab
Prefab View for render pass
```

These are render pass nodes such as `CompositionTargetRenderPass`, `ClearRenderPass`, `GatherLightsRenderPass`, `DrawObjectsRenderPass`, `BlitRenderPass`, `Group Render Pass`, and `PipelineStateRenderPass`. They organize the rendering flow, FBO/MRT outputs, clearing, full-screen computation, object drawing, and final compositing.

Modifications to RenderPass Tree nodes include:

- Creating, moving, or configuring render pass nodes.
- Setting `CompositionTargetRenderPass.PixelFormatN`, `DepthTextureFormat`, `ClearRenderPass.ClearColorN`, and `ClearDepth`.
- Configuring Blit materials and Blit texture input slot bindings.
- Configuring `DrawObjectsRenderPass.ObjectSource`, camera, and matrix source.
- Adjusting pass order, Group hierarchy, and Prefab View connections.

### Disambiguation Rules

- When the user says "make this object/these objects/all objects participate in the effect", first find the actual object nodes in the Node Tree, then check whether these objects are drawn by the render pass `ObjectSource`; do not directly create or rename a Draw Objects pass.
- When the user says "add properties or material parameters to a scene node/object node", modify the object or parent node in the Node Tree by default; modify the RenderPass Tree only when the user explicitly says "properties on the pass node".
- Enter the RenderPass Tree only when the user says "modify pass / add pass / pass node binding / Composition Target / Blit".
- `DrawObjectsRenderPass` is not an object node. It is only the pass responsible for drawing Node Tree objects in a render pass. It selects actual objects through `ObjectSource` and tag filters.
- `Prefab View3D` / `Prefab View2D` are content nodes in the Node Tree; `Prefab View` / `RenderPassView.RenderPassPrefab` in RenderPass is a render pass prefab reference. Their names are similar but their semantics are different, so judgment must be based on the tree they belong to.
- If the user only says "node" and the context is unclear, first judge by property names: `Model3D.Material`, tag, mesh, transform, and Node3D properties usually belong to the Node Tree; `PixelFormatN`, `ClearColorN`, `BlitRenderPass.Material`, and `ObjectSource` usually belong to the RenderPass Tree.
- If it cannot be determined, ask first: "Is this node an object node in the Node Tree, or a pass node in the RenderPass Prefab?"

## Mandatory Decision Workflow

Before modifying RenderPass, the agent must reason in the following order:

1. Identify the effect type: full-screen post-process, G-buffer/MRT effect, object material sampling, shadow/depth producer, filter chain, final compositing.
2. List required buffers: color, depth, normal, mask, roughness, LUT, noise, history, shadow map, intermediate result.
3. Find existing producers: existing `CompositionTargetRenderPass`, `DrawObjectsRenderPass`, material MRT outputs, independent depth passes, imported textures, or reference assets in the project.
4. Fill missing producers: when object-related data is missing, first check object material outputs; when full-screen intermediate results are missing, create `CompositionTargetRenderPass + BlitRenderPass`; when sampleable depth is missing, set `DepthTextureFormat`.
5. Plan pass order: producers must appear before consumers; filters must be after the main algorithm; final merge/output must sample the last valid result.
6. Configure bindings: all texture, matrix, camera, LUT, and parameter sources must be unique and have correct paths.
7. Configure material outputs and parameter placement: MRT output locations, material type macros, uniform bindings, object parameters, and render pass parameters must match.
8. Execute the validation checklist. Do not claim the effect is complete if checks do not pass.

## RenderPass Roles

`CompositionTargetRenderPass` is the FBO/MRT producer. It creates up to four color targets and one sampleable depth texture. Downstream passes can only reference `ResultTexture0/1/2/3` and `ResultDepthTexture` as input sources through binding expressions.

`ClearRenderPass` initializes the current `CompositionTargetRenderPass` color/depth/stencil buffers. Whenever `ClearRenderPass` is used under a `CompositionTargetRenderPass`, set `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` by default, because compute passes without an explicit `PixelFormat0` may still have a default color0 output. Every additionally enabled color target must have the corresponding `ClearColorN`; a depth texture or depth buffer usually must have `ClearDepth = 1.0`.

`GatherLightsRenderPass` gathers lights for child `DrawObjectsRenderPass` nodes. Object drawing passes that need lighting must be placed under `Gather Lights`.

`DrawObjectsRenderPass` is the connection point among Node Tree objects, materials, and RenderPass. It determines which objects output into the current target through `DrawObjectsRenderPass.ObjectSource`, tag filters, camera, matrices, and object materials.

`BlitRenderPass` is the full-screen computation and compositing node. It executes a shader through `BlitRenderPass.Material`, and passes upstream textures to the samplers/uniforms used by that Blit material through Blit's texture input slots. In the Kanzi API, these default input slots are usually exposed as `BlitRenderPass.Texture0/1/2/3` or tool-supported `TextureN`; the agent should create binding expressions for the Blit texture input slots actually exposed by the tool, instead of adding arbitrary properties with the same names.

`Group Render Pass` only organizes order and does not produce textures. Multi-pass effects are usually rooted at a Group and execute from top to bottom.

`PipelineStateRenderPass` is used to set local GPU states such as depth, stencil, blend, and cull. Do not hide these states implicitly in unrelated materials.

## Standard Pass Patterns

### Scene Preparation Pass

Used to draw the scene and output G-buffer data such as color/depth/normal/mask:

```text
Scene Preparation (CompositionTargetRenderPass)
|- Clear
|- Gather Lights
   |- Draw Objects
```

Must check:

- `CompositionTargetRenderPass.PixelFormat0` outputs scene color.
- When MRT such as normal, mask, and roughness is needed, set `PixelFormat1/2/3` continuously.
- When sampleable depth is needed, set `CompositionTargetRenderPass.DepthTextureFormat`; do not rely only on a depth renderbuffer.
- `ClearRenderPass.ClearColor0/1/2/3` corresponds one-to-one with enabled `PixelFormat0/1/2/3`.
- `DrawObjectsRenderPass.ObjectSource` covers objects that need to participate in the effect.
- Object materials actually write the corresponding shader output locations.

### Algorithm / Compute Pass

Used for full-screen algorithms such as SSR, SSAO, Bloom threshold, blur, and erode:

```text
Algorithm Output (CompositionTargetRenderPass)
|- Clear
|- Algorithm Blit
```

Must check:

- The algorithm pass is located after all input producers.
- The `BlitRenderPass.Material` of `Algorithm Blit` is the corresponding algorithm material.
- The material texture input slots of Algorithm Blit reference upstream `ResultTextureN` or `ResultDepthTexture` through binding expressions. In the Kanzi API/tooling, the receiving target may be displayed as `BlitRenderPass.Texture0/1/2/3` or corresponding `TextureN`.
- If the algorithm output will be used by later passes, the algorithm pass itself must also be a `CompositionTargetRenderPass`, not just a bare `BlitRenderPass`.
- If the algorithm pass contains a `ClearRenderPass`, set `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` even when `CompositionTargetRenderPass.PixelFormat0` is not explicitly set.

### Filter Chain Pass

Used for multi-stage filtering such as blur, erode, dilate, and temporal cleanup:

```text
Filter A (CompositionTargetRenderPass)
|- Clear
|- Blit A
Filter B (CompositionTargetRenderPass)
|- Clear
|- Blit B
```

Must check:

- Each filter stage has its own `CompositionTargetRenderPass` output.
- The receiving texture property of `Blit A` references the main algorithm output through a binding expression; the receiving texture property of `Blit B` references `Filter A`'s `CompositionTargetRenderPass.ResultTexture0` through a binding expression.
- The final merge samples the last output of the filter chain; do not accidentally sample the unfiltered intermediate result.
- Low-resolution filters can use `ResolutionDivisor`, but confirm that texel size or sampling step in the shader matches.

### Final Merge / Output Pass

Used to composite scene color and effect result into the final image:

```text
Final Merge (BlitRenderPass)
```

Or, when intermediate texture output is needed:

```text
Final Merge Output (CompositionTargetRenderPass)
|- Clear
|- Final Merge Blit
```

Must check:

- The final merge is after all producer, algorithm, and filter passes.
- Receiving texture properties or merge material uniforms in the merge pass reference scene color, effect result, mask/roughness, and other required inputs through binding expressions.
- If it is the final screen output, it can be a bare `BlitRenderPass`; if the result will be used by later passes, it must be wrapped in a `CompositionTargetRenderPass`.

## MRT And FBO Hard Rules

When adding or modifying MRT, the agent must handle all four types of changes together:

1. `CompositionTargetRenderPass.PixelFormatN`
2. `ClearRenderPass.ClearColorN`
3. shader `layout(location = N)` or equivalent output macro
4. the consumer's receiving property referencing `CompositionTargetRenderPass.ResultTextureN` through a binding expression

Hard rules:

- `PixelFormat0/1/2/3` enables color targets, and the results are read by downstream binding expressions through `ResultTexture0/1/2/3`.
- Do not configure MRT with skipped indices. When `ResultTexture2` is needed, confirm that the semantics and formats of `PixelFormat0`, `PixelFormat1`, and `PixelFormat2` are all explicit.
- If `PixelFormatN` is set, the corresponding `ClearColorN` must be set; the regular default value is `(0, 0, 0, 0)` unless the recipe explicitly specifies a different clear value.
- Special but common default rule: whenever a `CompositionTargetRenderPass` contains a `ClearRenderPass`, set `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` by default. This rule does not depend on whether `CompositionTargetRenderPass.PixelFormat0` is explicitly set, because many compute/filter/intermediate passes use the default color0 output.
- When a downstream shader needs to sample depth, `CompositionTargetRenderPass.DepthTextureFormat` must be set, and the consumer's texture/material property must reference `CompositionTargetRenderPass.ResultDepthTexture` through a binding expression.
- If `DepthTextureFormat` is not set, Kanzi may create only a depth renderbuffer; it can be used for depth testing, but not as a sampling input for later passes.
- The regular default value for `ClearRenderPass.ClearDepth` is `1.0`.
- The number of fragment shader outputs must match the enabled MRT targets. Without `layout(location = N)`, `gl_FragData[N]`, or the corresponding material macro, `ResultTextureN` will not contain the expected data.
- In Kanzi/PBR reference materials, `KANZI_SHADER_OUTPUT_NORMAL` can be used to enable normal output, and `KANZI_SHADER_RECEIVE_SSR_BLIT` can be used to enable SSR mask/roughness output; the exact macros must follow the project material or reference shader.

## ObjectSource And Tag Rules

`DrawObjectsRenderPass.ObjectSource` determines which Node Tree objects are drawn by the current pass. When modifying effects, the agent must check whether the objects really enter the producer pass.

Note: `DrawObjectsRenderPass` itself is not a rendered object node. It is a drawing pass in the RenderPass Tree; it selects actual object nodes in the Node Tree / Scene Graph through `ObjectSource`. When the user says "object node", "model", "mesh", or "object in the scene", the agent usually needs to find `Model3D` / `Node3D` / prefab instances in the Node Tree, not treat the `Draw Objects` pass as the object.

Must check:

- Whether objects that need to participate in the effect have tags included by the current `ObjectSource`.
- Whether objects that should not participate are excluded by tag filters.
- Whether untagged objects are included by the default root object source.
- Whether opaque/transparent layering requires two `DrawObjectsRenderPass` nodes or different tag filters.
- If only MRT output was added to a material, but the object is not drawn by that pass, the downstream `ResultTextureN` still will not contain that object's data.
- If the user requests "all objects" or "all objects under the scene node", first enumerate renderable objects in the Node Tree, then check whether these objects fall into the corresponding `ObjectSource`; do not only check how many `DrawObjectsRenderPass` nodes exist in the RenderPass Tree.

When an effect applies only to some objects, prefer controlling `ObjectSource` with tag filters rather than hard-coding object names in shaders.

## Binding Rules

Binding is the most common source of errors in RenderPass data chains. Before creating or modifying a binding, the agent must first identify the target node, because the path is resolved relative to the node that owns the binding.

### Binding Path Must Be Recomputed

Binding expressions in this document, recipes, and references are only examples of path shapes and must not be copied directly. Every time the agent creates a binding, it must recompute the relative path according to the actual render pass tree in the current project.

Calculate the binding path with these steps:

1. Find the target node where the binding is located, meaning the actual consumer node receiving a texture, matrix, or parameter.
2. Find the source node, meaning the producer node that provides properties such as `CompositionTargetRenderPass.ResultTextureN`, `ResultDepthTexture`, and `DrawObjectsRenderPass.ProjectionMatrix`.
3. Write the full hierarchy paths of both nodes inside the same RenderPass Prefab.
4. Count how many `../` segments are needed from the target node to reach the common parent node.
5. Then write the path from the common parent node down to the source node name.
6. Finally append the source property name with its type prefix, for example `CompositionTargetRenderPass.ResultTexture0`.
7. Check that the producer executes before the consumer; a correct path is still invalid if the order is wrong.

Forbidden practices:

```text
Do not copy examples such as {@../../Scene/...}, {@../../../Scene/...}, or similar paths from a recipe.
Do not guess the number of ../ segments from node names.
Do not calculate the relative path from the prefab root unless the binding target node itself is the root node.
Do not ignore intermediate Group, Composition Target, Gather Lights, Draw Objects, or Prefab View hierarchy levels.
```

Examples only indicate that "the relative path starts from the target node":

```text
If the target Blit is at /Pipeline/SSR/Buffer SSR/SSR Blit
and source Scene is at /Pipeline/Scene
the path may need {@../../../Scene/CompositionTargetRenderPass.ResultDepthTexture}

If the target Blit is at /Pipeline/Final Merge
and source Scene is at /Pipeline/Scene
the path may be {@../Scene/CompositionTargetRenderPass.ResultTexture0}
```

Whether `@../../../Scene` or `@../Scene` is correct depends only on the real node hierarchy. The agent must inspect the actual hierarchy before choosing, and must not apply examples from this document or a recipe directly.

### ResultTexture Is Source Only

`CompositionTargetRenderPass.ResultTexture0/1/2/3` and `CompositionTargetRenderPass.ResultDepthTexture` are output properties of the producer pass and can only be referenced as sources in binding expressions. The agent must not treat them as ordinary input properties to directly add, set, or assign on `BlitRenderPass`, `DrawObjectsRenderPass`, materials, or object nodes.

Correct approach:

1. On the receiving node, identify the actual input target required by the consuming material, such as the `Texture0` / `Texture1` input slot used by a Blit material, or properties such as `Texture0`, `DepthTexture`, and `ShadowMapTexture` on a Draw Objects / render pass node for use by material uniforms.
2. Create a binding on this receiving property.
3. Reference the producer's `CompositionTargetRenderPass.ResultTextureN` or `CompositionTargetRenderPass.ResultDepthTexture` in the binding expression.

Forbidden practices:

```text
Do not directly add or set ResultTexture0 on the consumer.
Do not directly add or set ResultDepthTexture on the consumer.
Do not treat ResultTexture0/ResultDepthTexture as input property names for Blit or Draw Objects.
```

Path shape examples; the actual number of `../` segments must be recomputed according to the current node hierarchy:

```text
Receiving target: the Texture0 input slot of the Blit material
Tool/API representation: usually BlitRenderPass.Texture0 or BlitRenderPass.Texture0Property
binding expression: {@../../../Scene/CompositionTargetRenderPass.ResultDepthTexture}
```

```text
Receiving target: the Texture1 input slot of the Blit material
Tool/API representation: usually BlitRenderPass.Texture1 or BlitRenderPass.Texture1Property
binding expression: {@../../../Scene/CompositionTargetRenderPass.ResultTexture1}
```

```text
Receiving property: Texture0 / DepthTexture / ShadowMapTexture on Draw Objects or its render pass node
binding expression: {@../../../Scene/CompositionTargetRenderPass.ResultTexture0}
material uniform binding: ##RenderPass/Texture0
```

### Texture Binding

MRT and FBO outputs are only sources in binding expressions and are referenced from the producer `CompositionTargetRenderPass` node:

```text
CompositionTargetRenderPass.ResultTexture0
CompositionTargetRenderPass.ResultTexture1
CompositionTargetRenderPass.ResultTexture2
CompositionTargetRenderPass.ResultTexture3
CompositionTargetRenderPass.ResultDepthTexture
```

Consumers are usually:

```text
Texture input slots of the Blit material, possibly displayed in tools/API as BlitRenderPass.Texture0/1/2/3 or TextureN
Texture properties on Draw Objects / render pass nodes for material uniforms
material uniform binding, for example ##RenderPass/Texture0
```

Common binding expression source path shapes, not to be copied directly:

```text
Blit is a child node of Composition Target:
{@../CompositionTargetRenderPass.ResultTexture0}

Blit and Composition Target are siblings:
{@../Scene Preparation/CompositionTargetRenderPass.ResultTexture0}

Depth texture:
{@../Scene Preparation/CompositionTargetRenderPass.ResultDepthTexture}
```

Hard rules:

- The node where the binding expression is located is the receiver, not the producer.
- Every binding must first confirm the target node, source node, common parent, and real relative path; the number of `../` segments in examples is not universal.
- `ResultTexture0/1/2/3` and `ResultDepthTexture` always appear on the right-hand source path of the binding expression; the receiving side should be the Blit material texture input slot or the texture property actually required by the material.
- Kanzi API documentation confirms that Blit has default input slots such as `Texture0Property` and `Texture1Property`; however, if the current MCP/Studio tool does not expose them as bindable targets, do not forcibly add properties with the same names. Bind the `Texture0` / `Texture1` uniform or texture input property actually exposed by that Blit material.
- Do not use prefab names from Library in paths; paths navigate along the render pass tree.
- Referenced properties must include their type prefix, for example `CompositionTargetRenderPass.ResultTexture0`.
- If there are multiple same-named passes or multiple candidate producers, confirm the unique source by order, purpose, and existing bindings; do not guess the wrong scene color or depth.

### Camera And Matrix Binding

Effects that depend on screen-space reconstruction, such as SSR, SSAO, SSGI, DOF, and fog, must ensure that texture, depth, projection, and camera matrix come from the same scene/camera chain.

Matrix sources:

```text
DrawObjectsRenderPass.ProjectionMatrix
DrawObjectsRenderPass.CameraMatrix
DrawObjectsRenderPass.CameraPosition
DrawObjectsRenderPass.ViewPosition
DrawObjectsRenderPass.NearFarPlane
```

Rules:

- Use matrices from the same `DrawObjectsRenderPass` that generated scene color/depth.
- If a preparation pass contains multiple `DrawObjectsRenderPass` nodes, prefer the one that generated the target buffer; if it cannot be determined, choose the main opaque scene draw rather than transparent or special mask draw.
- When an inverse matrix is needed, use `inverse(...)` in the binding expression; do not create a handwritten matrix parameter with no source.
- If `RenderPass.Camera` uses a non-default camera, first confirm the camera alias or explicit path, then use that camera chain.

Path shape examples; actual hierarchy must be recomputed:

```text
PROJECTION = {@../Scene Preparation/Gather Lights/Draw Objects/DrawObjectsRenderPass.ProjectionMatrix}
PROJECTION
```

```text
PROJECTION = {@../Scene Preparation/Gather Lights/Draw Objects/DrawObjectsRenderPass.ProjectionMatrix}
inverse(PROJECTION)
```

### RenderPass Property To Material Binding

When an object material needs to use textures, matrices, LUTs, or parameters on a render pass, adding a property on the render pass node is not enough. The material type uniform binding must be checked to ensure it points to the render pass.

Rules:

- Texture/uniforms for Blit materials usually come from Blit texture input slots. The Kanzi API defines these default slots as `BlitRenderPass.Texture0Property`, `Texture1Property`, and so on; in Studio/MCP tooling, bind the receiving target actually exposed by the tool. These receiving targets then connect to upstream `ResultTextureN` through binding expressions.
- Properties on `DrawObjectsRenderPass` do not automatically override object material uniforms; the object must be drawn by that Draw Objects `ObjectSource`, and the material type binding must use `##RenderPass/...` or the correct render pass reference. Upstream textures are still bound to actual material properties on Draw Objects / render pass nodes through binding expressions, not by directly setting `ResultTextureN`.
- If the original material uniform binding is `./ShadowMapTexture` but the material actually needs to sample a shadow map provided by a render pass, change the source to something like `##RenderPass/ShadowMapTexture`; at the same time, `ShadowMapTexture` itself must be a real receiving property on the render pass / Draw Objects node, and it must reference the shadow map producer through a binding expression.
- When object node properties, parent node properties, material defaults, and render pass properties all exist, make the priority explicit and avoid same-named properties resolving to the wrong node.

## Material Output And Parameter Placement

Materials in render effects may be producers or consumers. The agent must distinguish these roles when modifying materials.

Before modifying a material, first confirm that the material is actually used by this effect. Modify only the `Model3D.Material` applied to the target object node, or the `BlitRenderPass.Material` set on the target render pass blit node. Do not modify a material that is not used by the target object, target pass, or current data chain, even if it has a similar name, is in the same directory, or comes from the same reference asset.

### Material As Producer

When object materials are used to output MRT buffers, check:

- Whether the shader writes the corresponding `layout(location = N)` or `gl_FragData[N]`.
- Whether the material type enables the corresponding macro.
- Whether `CompositionTargetRenderPass.PixelFormatN` is enabled.
- Whether `ClearColorN` is set.
- Whether receiving properties in downstream passes reference `ResultTextureN` through binding expressions.

Example semantics:

```text
location 0 -> scene color
location 1 -> normal
location 2 -> mask / roughness / SSRMask
location 3 -> custom data
```

The exact semantics must follow the recipe and project material, and must not be guessed only from the location number.

### Missing Material Macro Support

If a specific effect recipe requires enabling a macro definition on the target PBR material, but the actual PBR material currently in use does not have that macro, the corresponding shader branch, or the corresponding uniform / varying / output logic, the agent must not simply force-add the macro to the material type's preprocessor definitions.

Rules:

- First confirm that this PBR material is the material actually used by the target object node; do not modify an unused reference material or same-named material.
- Based on the reference PBR shader / `.kzexport` specified by the effect recipe, migrate the minimal shader code required by that macro into the target PBR material, including necessary `#if` branches, uniforms, varyings, shader outputs, helper functions, and final shading/output logic.
- After migrating code, add or enable that macro definition in the target material type's preprocessor definitions.
- Do not directly replace the entire user material, and do not migrate large blocks of reference shader logic unrelated to the current effect. Add only the minimal code path that the current macro actually depends on.
- If the target PBR shader structure differs too much from the reference to safely migrate the minimal logic, first ask the user whether importing the reference material, replacing the specified material, or manually rewriting the shader is allowed.

### Sync Uniforms After Shader Or Macro Changes

After the agent modifies material shader code, adds/removes uniforms, or enables/disables material type macros, it must immediately run `Sync with Uniforms` once on that material type.

Rules:

- `Sync with Uniforms` is a mandatory step after shader/macro changes, not optional cleanup.
- Whenever material shader code or material type macros are modified, `Sync with Uniforms` must be called; do not skip it even if it appears that no uniform was added, removed, or renamed.
- If the sync process prompts to create properties, choose `Yes` for all.
- If the sync process prompts to delete properties, choose `Yes` for all.
- After sync, recheck material properties, uniform bindings, render pass receiving properties, and default values to ensure they still match the current effect data flow.
- Do not configure bindings that depend on newly added uniforms before sync; if they were already configured, recheck after sync that the bindings still point to the correct properties.

### Material As Consumer

When a material samples render pass results, check:

- Whether the texture uniform or receiving texture property references the correct producer's `ResultTextureN` or `ResultDepthTexture` through a binding expression.
- Whether matrix/camera parameters come from the same scene draw pass.
- Whether external textures such as LUT/noise/history have clear sources.
- When an object material consumes render pass data, whether the material type binding explicitly points to the render pass.

### Parameter Placement

Parameters should be close to where they are actually used:

- Material default parameters: common defaults for the algorithm or material.
- Object node or parent node parameters: per-object strength, mask, roughness, or participation switch.
- `BlitRenderPass` or algorithm pass parameters: radius, threshold, sample count, step, kernel, debug switch.
- Merge pass parameters: final strength, blend mode, exposure, color, final debug view.
- RenderPass Prefab root parameters: global settings shared by multiple passes or the prefab.

Rules:

- If multiple objects use the same material type but need different parameters, put the parameters on the object or its parent node.
- If different objects have very different shader logic, create different materials or material types; do not force many branches into one material.
- If the same shader only needs different macro switches, create or reuse the corresponding material type.
- If a Node Tree property is needed by RenderPass Prefab computation, pass it to the corresponding RenderPass Prefab through `To Source` or exposed prefab properties.

## Multi-Pass And Multi-Prefab Rules

RenderPass Prefabs are usually located under `Library > Rendering > Render Pass Prefabs`. `Viewport2D.RenderPassPrefab` determines which render pass prefab is used by the current viewport.

Recommended structure for multi-pass effects:

```text
Effect Pipeline (Group Render Pass)
|- Depth / Shadow Producer
|- Scene Preparation
|- Algorithm Output
|- Filter / Cleanup
|- Optional Prefab View
|- Final Merge / Output
```

Rules:

- Kanzi executes render passes from top to bottom according to prefab hierarchy. Data dependencies must be satisfied by order.
- The main flow of one effect should preferably be placed under the same Group to make producer/consumer order easier to judge.
- `Prefab View` is used to reference another RenderPass Prefab. Its `RenderPassView.RenderPassPrefab` must point to the referenced prefab.
- When sharing properties across prefabs, prefer root node properties, `##Template`, exposed Prefab View properties, or explicit binding connections; do not write unresolved relative paths.
- If the output of one pass needs to be used by another prefab, confirm whether the producer's `ResultTextureN` / `ResultDepthTexture` can be resolved in the target prefab's binding expression source path, or whether it has been relayed through prefab root properties, Prefab View, `##Template`, or another actual receiving property.
- Complex effects may be split across multiple prefabs, but the agent must explain the inputs, outputs, and connection points of each prefab.

## Agent Auto-Fix Policy

Common missing items that the agent may fix automatically:

- A `CompositionTargetRenderPass` contains an existing `ClearRenderPass`, but lacks `ClearRenderPass.ClearColor0`. Even without an explicit `PixelFormat0`, it should be filled as `(0, 0, 0, 0)`.
- `PixelFormatN` is enabled but `ClearColorN` is missing.
- Depth needs to be sampled but `DepthTextureFormat` is missing.
- A shader output location exists but the corresponding `PixelFormatN` is not enabled.
- Producer and consumer already exist, but the Blit texture input slot or material receiving property binding expression is wrong or missing.
- The final merge samples the main algorithm output, but the recipe requires sampling the filtered/eroded output.
- `DrawObjectsRenderPass.ObjectSource` clearly does not cover the target object tag.
- Matrix bindings for screen-space effects such as SSR and SSAO do not come from the scene preparation draw pass.

Cases where the agent should ask the user:

- The main scene preparation pass cannot be uniquely identified.
- The final output/merge pass cannot be uniquely identified.
- Multiple materials could all be target object materials, and tags, usage relationships, and node names cannot determine the right one.
- The user's custom shader needs major rewriting that may overwrite business logic.
- Multiple implementation routes have clear trade-offs, such as object material calculation vs full-screen blit, real-time calculation vs LUT, or quality vs performance.

Do not ask the user only because parameter defaults are uncertain. Use defaults from the recipe or reference asset first, and tell the user the tunable range after completion.

## Validation Checklist

After every RenderPass, MRT, material, or binding modification, the agent must validate each item:

- Every required buffer has a clear producer.
- "Objects/scenes/mesh/prefab nodes" and "pass/pass nodes" mentioned by the user have been located separately according to Node Tree and RenderPass Tree and have not been mixed.
- Every producer executes before its consumer in render pass order.
- Every binding expression has been recomputed from the real target/source hierarchy in the current project, and no `../` count from a recipe/reference was copied.
- Every `CompositionTargetRenderPass.PixelFormatN` has a corresponding `ClearColorN`.
- Every `CompositionTargetRenderPass` that contains a `ClearRenderPass` has at least `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` set, even if `PixelFormat0` is not explicitly set.
- Every depth texture that needs to be sampled is generated through `DepthTextureFormat`, and consumer receiving properties reference `ResultDepthTexture` through binding expressions.
- Shader output `layout(location = N)`, material macro, `PixelFormatN`, and `ResultTextureN` semantics are consistent.
- Modified materials are actually used by the target object node or target `BlitRenderPass`; unused materials have not been modified.
- If the effect-required PBR macro was missing from the original material, the minimal shader logic required by that macro has first been migrated from the reference PBR, then the macro has been enabled in preprocessor definitions, and `Sync with Uniforms` has been run.
- Materials with modified shader, uniform, or material type macros have run `Sync with Uniforms`, and all create/delete property prompts were answered `Yes`.
- `DrawObjectsRenderPass.ObjectSource` covers objects that need to output buffers.
- Object tags match tag filters.
- Blit texture input slots or material receiving properties reference the correct producer through binding expressions.
- Matrix, depth, color, and normal come from the same scene/camera chain.
- When object materials sample render pass properties, material type binding points to `##RenderPass` or an explicit render pass source.
- Downstream filter chain stages sample the previous filter output.
- Final merge samples the final effect result, not the wrong intermediate result.
- `Viewport2D.RenderPassPrefab` or Prefab View connects to the correct prefab.
- User-tunable parameters have default values and are placed on reasonable nodes.

## Failure Diagnosis

Effect is completely black:

- Check whether the producer pass executes before the consumer.
- Check whether `PixelFormatN`, `ClearColorN`, and shader output locations match.
- Check whether the Blit texture input slot binding expression references the correct producer's `CompositionTargetRenderPass.ResultTextureN`.
- Check whether `ResultTextureN` / `ResultDepthTexture` was mistakenly added or set on the consumer instead of creating a binding expression on the actual receiving property.
- Check whether the object is drawn by `ObjectSource`/tag filter.

Depth, SSR, SSAO, DOF, and other screen-space effects are incorrect:

- Check whether `DepthTextureFormat` is set, rather than only having a depth renderbuffer.
- Check whether depth, color, normal, projection, and view matrix come from the same scene draw pass.
- Check whether near/far, inverse projection, and camera matrix bindings are correct.

Reflection, AO, or mask only affects some objects or does not work at all:

- Check whether object tags enter `DrawObjectsRenderPass.ObjectSource`.
- Check whether object materials actually enable the corresponding MRT output macro.
- Check whether per-object parameters are 0 or overwritten by parent node/material defaults.

Final image has no effect but intermediate buffers are normal:

- Check whether final merge pass is last.
- Check whether final merge samples the last output of the filter chain.
- Check whether the merge material enables the corresponding macro, such as SSR's `USE_SSR`.
- Check whether final output is a bare blit or needs to be wrapped in `CompositionTargetRenderPass` for later use.

Binding is invalid:

- Check whether the path is relative to the binding target node.
- Check whether example `@../../` or `@../../../` paths were copied instead of recalculating from the current target/source hierarchy.
- Check whether the source node is a sibling of the target, a child under an ancestor, or referenced across Prefab View; different relationships require different relative paths.
- Check whether a prefab/library name was mistakenly used in the path.
- Check whether the source property name in the binding expression has a type prefix, for example `CompositionTargetRenderPass.ResultTexture0`; do not write this source property name as a consumer-side property.
- Check whether same-named nodes cause the path to resolve to the wrong pass.

## Knowledge Usage

When the agent needs uncertain Kanzi knowledge, verify it in this order:

1. `00_effects_cookbook_base.md`: confirm effect data flow, buffer design, pass patterns, and common decisions.
2. Specific effect recipes, such as `ScreenSpaceReflection(SSR).md`: confirm the effect's required inputs, pass chain, material macros, bindings, and default parameters.
3. This file: confirm hard constraints for RenderPass, MRT, FBO, Clear, Binding, ObjectSource, and Prefab.
4. `../03_domain_concepts/render-pass-reference.md`: confirm Kanzi RenderPass types, property names, and standard hierarchy.
5. `../03_domain_concepts/binding-expressions.md`: confirm binding expression syntax, paths, and functions.
6. Reference shaders and `.kzexport` files in the same directory: confirm uniform names, shader outputs, macros, and material parameters.
7. Use Kanzi MCP to search official knowledge when necessary, especially for property names, RenderPass behavior, MRT/depth texture, and binding syntax.

If the materials are insufficient, the agent should first implement a minimal verifiable data chain and state assumptions, unconfirmed points, and recommended validation items in the response.
