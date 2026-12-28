# Render Effects Cookbook Base

## Purpose

This overview helps agents understand and implement a class of Kanzi render effects that depend on MRT, FBOs, intermediate textures, full-screen `BlitRenderPass` passes, and final compositing. It is not a fixed checklist for one specific effect, but a generalized reasoning framework: when a detailed recipe does not exist, reference code is incomplete, or the user asks for a more flexible effect, the agent can still infer which buffers are needed, who produces them, which pass consumes them, how to bind them, how to composite them, and how to validate the result.

Applicable effects include, but are not limited to:

- Shadow: shadow map
- Reflection: SSR reflection, planar reflection, IBL cube reflection
- Ambient Occlusion: SSAO, HBAO
- GI: SSGI
- Depth of Field
- Bloom
- Refraction: SSR refraction
- Screen Space Subsurface Scattering
- Screen Space Volumetric Light / Fog

## Mental Model

Treat these effects as data flow, not as fixed node trees:

```text
Visual goal
  -> Required buffers
  -> Buffer producers
  -> Intermediate FBO textures
  -> Algorithm consumers
  -> Filter or cleanup passes
  -> Merge or material sampling
  -> Tunable parameters and validation
```

The key to implementing complex effects is not "which node to create first", but answering these questions:

- What should the effect ultimately change: scene color, object material, lighting, mask, depth, or post-processing output?
- What inputs does the algorithm need: color, depth, normal, mask, roughness, motion, light, noise, LUT, history?
- Do these inputs already exist? If not, should they be provided by object materials, MRT, an independent pass, external textures, or a generation pass?
- Where should the algorithm run: inside object materials, in a full-screen blit, in a multi-stage filter chain, or in the final merge pass?
- Who will use the result: a later blit, an object material uniform, final color grading, a debug view, or another effect?

## Generic Effect Inference Workflow

When there is no detailed recipe, the agent should infer the implementation in this order:

1. Clarify the visual goal and output. First determine whether the effect changes the final image, object shading, generates a lookup texture, or provides intermediate data for other effects.
2. Infer required buffers. List the required inputs based on the algorithm: color, depth, normal, mask, roughness, motion, light, noise, LUT, history, and so on.
3. Find existing producers. Inspect existing `CompositionTargetRenderPass`, `DrawObjectsRenderPass`, depth passes, render target textures, material outputs, and external textures in the project.
4. Design producers for missing data. When per-object data is missing, prefer MRT output from object materials; when global data is missing, consider an independent pass; when a kernel/LUT is missing, consider one-time generation or imported resources.
5. Choose the algorithm consumer. Full-screen screen-space algorithms usually belong in a `BlitRenderPass` material; object-related final shading can stay in object materials; multi-stage effects should be split into multiple algorithm/filter passes.
6. Plan pass order. Producers must execute before consumers; filter passes come after the main algorithm; merge passes come before final output.
7. Design bindings. Bind `ResultTexture0/1/2/3`, `ResultDepthTexture`, camera/projection matrices, LUTs, noise, history textures, and other inputs to the material uniforms that consume them.
8. Expose parameters. Put visual-intent parameters where users can easily tune them, and put algorithm quality parameters on the algorithm material or blit pass.
9. Add validation. Verify that each input is non-empty, pass order is correct, bindings come from the same camera/scene chain, and the final merge samples the correct result.

## Buffer Design Guide

Common buffer purposes and sources:

| Buffer | Typical producer | Typical consumer |
| --- | --- | --- |
| Scene color | Main `CompositionTargetRenderPass.ResultTexture0` | merge pass, SSR, bloom, DOF, color grading |
| Depth | `CompositionTargetRenderPass.ResultDepthTexture` or depth-only pass | SSR, SSAO, DOF, fog, shadow compare |
| Normal | Object material MRT output | SSR, SSAO, SSGI, lighting reconstruction |
| Mask | Object material MRT output or mask pass | merge pass, selective effect, stencil-like control |
| Roughness / strength | Object material MRT channel or material uniform | reflection blur, effect intensity, merge weighting |
| Motion / history | previous frame render target or custom pass | temporal filtering, motion blur, TAA-like effects |
| Noise | texture resource or procedural shader | dithering, sampling rotation, volumetric jitter |
| LUT / kernel | imported texture or one-time generation pass | IBL filtering, color grading, convolution kernels |

When designing buffers, prefer reusing existing targets. Add an MRT target, independent pass, or external resource only when the existing data cannot express the algorithm input. When adding MRT, always check the material output location, `PixelFormat`, clear value, and downstream binding together.

## Pass Design Patterns

### G-buffer Preparation + Full-screen Algorithm + Merge

Suitable for SSR, SSAO, SSGI, some refraction effects, screen-space SSS, and similar effects. Object materials output color, normal, mask, roughness, and other data through MRT; the preparation pass generates FBO textures; the algorithm pass computes an intermediate result using a full-screen blit; the merge pass composites the result back into scene color.

### Depth-only Producer + Object Material Sampling

Suitable for effects such as shadow maps. An independent depth pass generates a depth texture; object materials sample that texture through uniform binding and complete the final calculation during object shading. This type of effect may not need a separate merge pass.

### Multi-pass Filter Chain

Suitable for bloom, blur, erode, dilate, DOF, volumetric blur, and similar effects. The main algorithm first generates an intermediate texture, then one or more filter passes process it. The final merge should sample the last output of the filter chain, not the original intermediate result.

### LUT / Kernel Generation + Runtime Sampling

Suitable for IBL filtering, BRDF LUTs, kernel precompute, and some color grading or convolution effects. First generate or import the LUT/kernel, then sample it in object materials, an algorithm pass, or a merge pass.

### Object Material Direct Integration

Suitable when the final effect must be tightly coupled with the lighting model, material properties, or per-object state. The render pass only provides intermediate textures, and the final calculation happens in the object material. In this case, the focus is uniform binding and material macros, not a full-screen merge.

## Kanzi Component Roles

- `CompositionTargetRenderPass`: Creates FBO outputs. Use `PixelFormat0/1/2/3` to enable color targets, and use `DepthTextureFormat` to generate a sampleable depth texture.
- `ClearRenderPass`: Initializes the current pass color/depth/stencil targets. After enabling an MRT target, set a reasonable default value for the corresponding `ClearColorN`; regular depth clear uses `1.0`.
- `DrawObjectsRenderPass`: Draws objects and executes object materials. It is usually the producer of per-object buffers such as color, normal, mask, and roughness.
- `BlitRenderPass`: Executes a full-screen material. It usually consumes upstream `ResultTexture`, `ResultDepthTexture`, matrices, noise, or LUTs, and outputs an intermediate effect texture.
- Material / Material Type: Defines shaders, macros, uniforms, and output locations. Object materials often act as buffer producers, while post-process materials often act as algorithm or merge consumers.
- Binding: Connects upstream pass results or node properties to material uniforms. Prefer binding to the unique upstream producer; when the path is uncertain, adjust the expression according to the node hierarchy.

## Material Reasoning

Object materials are usually buffer producers in these effects, but they may also be final consumers.

Priority:

1. Reuse existing PBR or custom materials in the project, and check whether the required outputs, macros, and uniforms already exist.
2. If outputs are missing, migrate only the minimal required shader logic, such as normal, mask, roughness, and strength.
3. If the shader differs significantly, do not directly replace the user's material; first describe the missing data and ask whether importing the reference material or modifying the specified material is allowed.

MRT output must satisfy all of the following:

- The shader has an explicit `layout(location = N)` or equivalent output macro.
- The corresponding `CompositionTargetRenderPass.PixelFormatN` is enabled.
- The clear pass configures the corresponding `ClearColorN`.
- The downstream pass binding points to the same target's `ResultTextureN`.

## Render Pass Reasoning

`CompositionTargetRenderPass` is used to generate FBO results. When enabling multiple color targets, use `PixelFormat0/1/2/3`; when sampleable depth is required, set `DepthTextureFormat` and bind `ResultDepthTexture` in subsequent passes.

`BlitRenderPass` is used to execute a full-screen material. It usually consumes the previous stage's `ResultTexture`, `ResultDepthTexture`, camera matrix, projection matrix, noise, LUT, or history texture.

`DrawObjectsRenderPass` is used to draw objects and produce material outputs. Screen-space algorithms that depend on camera or projection must ensure texture, depth, and matrices come from the same scene/camera chain.

Pass order must follow data dependencies:

```text
producer pass -> consumer pass -> filter pass -> merge/output pass
```

If order cannot be confirmed, first infer it from the unique candidate, node naming, and existing output chain; if it is still not unique, ask the user which pass is the main scene output and which pass is the final output.

## Decision Policy

The agent should automatically handle:

- Uniquely identifiable main scene pass, final blit, materials, and reference assets.
- Common configuration gaps such as existing but missing `PixelFormat`, clear value, binding, or macro definition.
- Default pass order that can be inferred from the specific recipe or this overview.
- Producer/consumer relationships that can be uniquely inferred from node names, upstream outputs, and downstream bindings.

The agent should use these default strategies:

- Prefer reusing existing materials and passes before importing reference assets.
- Use existing default values or conservative visible values for parameters first, then tell the user the tunable range after completion.
- For filter/cleanup passes, enable or disable them by default according to the specific recipe.
- For unknown effects, first build the minimal verifiable data chain, then add the algorithm and merge incrementally.

The agent should ask the user only when safe automatic judgment is impossible:

- The visual goal is unclear, such as effect strength, affected objects, or whether the effect is applied globally.
- Multiple candidate passes, materials, or objects are all reasonable and cannot be uniquely identified.
- The user's custom shader must be replaced or heavily modified.
- The implementation route has meaningful trade-offs, such as object material implementation vs full-screen pass, real-time calculation vs LUT, or quality vs performance.

## Unknown Effect Handling

When the user requests an effect that is not covered by a detailed recipe:

1. Use this overview to draft an implementation first, describing required buffers, producers, consumers, pass chain, merge method, and parameter placement.
2. Use existing materials in the Knowledge folder to confirm uncertain Kanzi property names, render pass behavior, binding methods, or material capabilities.
3. If algorithm details are missing, do not invent a complex shader from nothing; first implement a verifiable data chain and a minimal shader skeleton. Ask the user only when the visual goal or algorithm reference is truly insufficient.
4. Prefer small steps that are tunable, debuggable, and easy to roll back. For example, output a debug buffer first, then connect the algorithm, then connect the merge.
5. After completion, provide a validation checklist instead of only saying "nodes have been added".

## Parameter Placement

Parameters should be close to where they are used:

- Object material parameters: whether the object participates in the effect, mask, roughness, strength, per-object tuning.
- Algorithm material parameters: radius, threshold, sample count, quality, maximum distance, kernel size.
- Filter pass parameters: blur radius, erode/dilate strength, temporal weight, mipmap level.
- Merge material parameters: final strength, color, exposure, blend mode, debug switch.

If a parameter affects the user's visual intent, expose it on a material property, object node, or parent node. If a parameter only affects algorithm quality, it can remain on the algorithm material or blit pass.

## Validation Checklist

After implementing or inferring any effect, check at least:

- Each required buffer has a clear producer.
- Each consumer texture/matrix/uniform binding points to the correct producer.
- `PixelFormatN` matches shader `layout(location = N)`.
- `DepthTextureFormat` is enabled only when depth sampling is needed, and `ResultDepthTexture` is bound.
- Clear color/depth matches target semantics; regular depth clear uses `1.0`.
- Pass order satisfies data dependencies.
- The merge pass samples the final effect output, not the wrong intermediate pass.
- User-tunable parameters are exposed and have default values or recommended ranges.

## Knowledge Usage

When uncertain knowledge is encountered, first search existing materials in the Knowledge folder instead of assuming external tools are available. Search in this order:

- This overview: confirm the common data flow and design patterns for MRT/FBO/full-screen effects.
- Specific effect recipe: confirm the pass chain, material parameters, bindings, and default strategy for that effect.
- Reference shaders / `.kzexport` files in the same directory: confirm material outputs, uniforms, texture slots, and macro definitions.
- Other Kanzi concept documents in Knowledge: confirm basic concepts such as `CompositionTargetRenderPass`, `ClearRenderPass`, `BlitRenderPass`, `DrawObjectsRenderPass`, and material binding.

If Knowledge does not contain enough information, first use the minimal verifiable implementation and state the missing basis and assumptions in the output.
