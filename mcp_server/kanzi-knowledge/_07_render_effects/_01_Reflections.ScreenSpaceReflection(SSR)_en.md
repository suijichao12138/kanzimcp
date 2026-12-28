# Screen Space Reflection (SSR) Recipe

## Purpose

Add screen space reflections to a Kanzi project. This recipe applies to projects that need simultaneous changes to object materials, scene MRT output, the SSR full-screen processing pass, and the final merge pass.

SSR is a concrete example of the `G-buffer preparation + full-screen algorithm + optional cleanup + merge` pattern in `../00_effects_cookbook_base.md`.

The SSR data flow is:

```text
Reflective objects material
  -> Scene composition target pass: color + normal + SSRMask + depth
  -> SSR blit pass: trace reflection in screen space
  -> Optional SSR erode pass: reduce holes and noisy artifacts
  -> Final merge blit: composite scene color and SSR result by SSRMask
```

## Required Inputs

- Scene color: `CompositionTargetRenderPass.ResultTexture0`
- Scene normal: `CompositionTargetRenderPass.ResultTexture1`
- SSR mask and roughness: `CompositionTargetRenderPass.ResultTexture2`
- Scene depth: `CompositionTargetRenderPass.ResultDepthTexture`
- Camera matrices from the `DrawObjectsRenderPass` that renders the same scene.

## Reference Assets

Reference folder: `01_SSR_Reference`

- `PhysicallyBased.kzexport`: PBR material reference with SSR mask output.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: shader reference for porting SSR output to another material.
- `SSR.kzexport`: main SSR material/pass asset.
- `SSR.frag.glsl` / `SSR.vert.glsl`: main SSR shader reference.
- `SSR_Erode.kzexport`: optional erode pass asset.
- `SSR_Erode.frag.glsl` / `SSR_Erode.vert.glsl`: optional erode shader reference.
- `SSRMerge_Blit.kzexport`: final merge material reference with `USE_SSR`.
- `SSRMerge_Blit.frag.glsl` / `SSRMerge_Blit.vert.glsl`: merge shader reference.

## Agent Decision Policy

### Automatic Judgment

The agent should first check whether the project already has a scene composition target pass that can output color, normal, SSRMask, and depth. If the current main scene output node, final output blit node, and PBR material in use can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing the project's existing PBR material and final color grading / blit material. Only when the shader logic required by SSR is missing should it refer to shaders in `01_SSR_Reference` and migrate code.

### Default Strategy

- Use the reference `SSR.kzexport` as the main SSR material by default.
- Enable `SSR_Erode` by default, because it can reduce graininess and artifacts in non-reflective regions.
- Use the reference `SSRMerge_Blit.kzexport` by default, or migrate its `USE_SSR`-related logic into the project's existing final blit material.
- Expose `ScreenSpaceReflectionStrength` and `ScreenSpaceReflectionRoughness` for user tuning by default; if the user did not specify values, first use existing project material defaults or set conservative visible initial values.

### Cases Requiring User Confirmation

Ask the user only in the following cases where reliable automatic judgment is impossible:

- The main scene preparation pass cannot be uniquely identified.
- The final output or final color grading blit cannot be uniquely identified.
- The project has multiple candidate materials, and it is impossible to determine which objects should receive SSR.
- A user custom shader needs to be modified, but its structure differs significantly from the reference `PhysicallyBased`.
- The user explicitly requests not to import reference assets, or requests using a specified material/specified node.

Do not ask the user only because default parameters are tunable. Parameters can first be set according to the default strategy, and the tunable range can be reported after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass that draws objects requiring reflections. Usually it is a `CompositionTargetRenderPass` containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. If the current main scene draws directly to final output, create or convert it into a preparation pass so that it outputs the color, normal, SSRMask, and depth required by SSR.
3. The SSR processing pass must be placed after the scene preparation pass and before the final merge/output pass. SSR depends on the scene pass `ResultTexture0/1/2` and `ResultDepthTexture`, so it cannot execute before these results are generated.

### 2. Configure Object Materials

Enable SSR output on object materials that need to produce reflections.

Prefer using the project's existing PBR material, and set the following macros or equivalent functionality:

- `KANZI_SHADER_OUTPUT_COLOR = 1`
- `KANZI_SHADER_OUTPUT_NORMAL = 1`
- `KANZI_SHADER_RECEIVE_SSR_BLIT = 1`

Output conventions in the reference `PhysicallyBased.frag.glsl`:

- color outputs to `layout(location = KANZI_SHADER_OUTPUT_COLOR_INDEX)`
- normal outputs to `layout(location = KANZI_SHADER_OUTPUT_NORMAL_INDEX)`
- SSRMask outputs to `layout(location = 2)`
- `outSSRMask.r = ScreenSpaceReflectionStrength`
- `outSSRMask.g = ScreenSpaceReflectionRoughness`

If the user specifies a custom material, first check whether it already has equivalent outputs. If not, add them by referring to `PhysicallyBased.frag.glsl` and `PhysicallyBased.vert.glsl`.

Agent output prompt:

```text
ScreenSpaceReflectionStrength controls reflection intensity. Recommended range: [0, 1]. Larger values make reflections stronger.
ScreenSpaceReflectionRoughness controls reflection blur and diffusion. Recommended range: [0, 1]. Larger values make reflections blurrier.
```

### 3. Configure Scene Preparation Pass

The main scene `CompositionTargetRenderPass` should output the following targets:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Normal | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |
| SSRMask | `CompositionTargetRenderPass.PixelFormat2` | `R16G16B16A16_FLOAT` |
| Depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`
- `ClearRenderPass.ClearColor1 = (0, 0, 0, 0)`
- `ClearRenderPass.ClearColor2 = (0, 0, 0, 0)`
- `ClearRenderPass.ClearDepth = 1.0`

### 4. Configure SSR Pass

Create an `SSR` group with this structure:

```text
SSR (Group)
|- Buffer SSR (CompositionTargetRenderPass)
|  |- Clear
|  |- SSR Blit
|- SSR Erode (CompositionTargetRenderPass, optional)
   |- Clear
   |- Erode Blit
```

`Buffer SSR` outputs the main SSR algorithm result. `SSR Blit` uses the main SSR material from `SSR.kzexport`, or a project material with equivalent uniforms.

`SSR Blit` binds the texture input slots / uniforms actually used by the Blit material, not by directly setting `ResultTextureN` or `ResultDepthTexture`. `ResultTextureN` and `ResultDepthTexture` only appear in source paths inside binding expressions.

Input semantics of `SSR Blit`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | Scene `CompositionTargetRenderPass.ResultDepthTexture` |
| `Texture1` input slot / uniform | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Texture2` input slot / uniform | Scene `CompositionTargetRenderPass.ResultTexture1` |
| `projection` uniform | Scene `DrawObjectsRenderPass.ProjectionMatrix` |
| `invProjection` uniform | `inverse(Scene DrawObjectsRenderPass.ProjectionMatrix)` |
| `view` uniform | Scene `DrawObjectsRenderPass.CameraMatrix` |

The binding expression path must be recomputed according to the real RenderPass Tree in the current project. The following expressions only indicate source property shapes and cannot be copied with the same number of `../` segments.

First confirm:

1. Which `SSR Blit` node or material input property is the binding target node.
2. The actual hierarchy of the scene preparation `CompositionTargetRenderPass` in the RenderPass Tree.
3. The actual hierarchy of the `DrawObjectsRenderPass` that generates scene color/depth/normal under that scene pass.
4. How many `../` segments are needed from the `SSR Blit` target node to the scene source node's common parent.
5. The scene pass executes before `SSR Blit`.

Path shape examples; the actual number of `../` segments must be recalculated:

```text
PROJECTION = {@<relative path from SSR Blit target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}
PROJECTION
```

```text
PROJECTION = {@<relative path from SSR Blit target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}
inverse(PROJECTION)
```

```text
VIEW = {@<relative path from SSR Blit target to Scene Draw Objects>/DrawObjectsRenderPass.CameraMatrix}
VIEW
```

Texture source paths must also be recalculated, for example:

```text
Depth source shape: {@<relative path from SSR Blit target to Scene>/CompositionTargetRenderPass.ResultDepthTexture}
Color source shape: {@<relative path from SSR Blit target to Scene>/CompositionTargetRenderPass.ResultTexture0}
Normal source shape: {@<relative path from SSR Blit target to Scene>/CompositionTargetRenderPass.ResultTexture1}
```

In different projects, the `Scene` pass may be at different relative hierarchy levels, so real paths must be used. Do not copy any fixed hierarchy from this recipe or a reference.

If `SSR Erode` is enabled, `Erode Blit` uses the material from `SSR_Erode.kzexport` and binds:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | `Buffer SSR`'s `CompositionTargetRenderPass.ResultTexture0`; path recalculated from the `Erode Blit` target node |

### 5. Configure Final Merge Pass

Find the blit or color grading pass that outputs the final image. Prefer judging by node naming, render pass order, and final output chain; if it still cannot be uniquely identified, ask the user which node is responsible for final output.

Prefer reusing the project's existing final blit material. If it does not have SSR merge logic, import `SSRMerge_Blit.kzexport`, or migrate the `USE_SSR`-related code by referring to `SSRMerge_Blit.frag.glsl`.

The merge material needs to enable `USE_SSR` or an equivalent macro. The merge pass texture input slots / material uniforms reference the following sources through binding expressions; do not directly set `ResultTextureN`, and do not copy relative paths from the SSR pass.

| Merge material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | Scene `CompositionTargetRenderPass.ResultTexture0`; path recalculated from the final merge node |
| `Texture1` input slot / uniform | SSR final result: `SSR Erode`'s `CompositionTargetRenderPass.ResultTexture0` if enabled, otherwise `Buffer SSR`'s `CompositionTargetRenderPass.ResultTexture0`; path recalculated from the final merge node |
| `SSRMask` uniform / texture input | Scene `CompositionTargetRenderPass.ResultTexture2`; path recalculated from the final merge node |

The merge logic in `SSRMerge_Blit.frag.glsl` uses `SSRMask.r` as reflection strength and `SSRMask.g` as roughness, samples the SSR result, and adds it to scene color.

## Default Parameters

Prefer using the default values carried by imported assets in `01_SSR_Reference`. If parameters need to be created or filled manually, use the following conservative initial values to avoid blocking the user over parameter choices:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `ScreenSpaceReflectionStrength` | `0.5` | Object reflection strength. If the user thinks it is too strong or too weak, adjust it to `[0, 1]`. |
| `ScreenSpaceReflectionRoughness` | `0.2` | Object reflection diffusion and blur amount. Larger values are blurrier; recommended range `[0, 1]`. |
| `HitThreshold` | reference asset default, otherwise `1.0` | SSR ray hit tolerance. Adjust only when reflection breaks or false hits are obvious. |

Enable `SSR_Erode` by default. If the project has a tight performance budget, or the user explicitly requests the fewest passes, disable this pass.

## Validation Checklist

After completion, check:

- The main scene pass executes before the SSR pass, and the SSR pass executes before the final merge/output pass.
- The Scene pass has `PixelFormat1`, `PixelFormat2`, and `DepthTextureFormat` enabled.
- `ClearDepth` is `1.0`.
- Object materials receiving SSR actually output color, normal, and SSRMask.
- Only objects whose `SSRMask.r` is non-zero produce reflections.
- The depth, color, normal, and matrix bindings of `SSR Blit` all come from the same scene / camera / draw objects pass.
- Every binding expression in `SSR Blit`, `SSR Erode`, and final merge has been recomputed according to the real target/source hierarchy in the current RenderPass Tree, and no `../` count from the recipe was copied.
- If `SSR Erode` is used, the final merge `Texture1` input slot / uniform references the erode pass `CompositionTargetRenderPass.ResultTexture0` through a binding expression; otherwise it references `Buffer SSR`'s `CompositionTargetRenderPass.ResultTexture0`.
- The final merge material enables `USE_SSR` or an equivalent macro.
- `ScreenSpaceReflectionStrength` and `ScreenSpaceReflectionRoughness` are exposed on the material, object node, or parent node for user tuning.

## Failure Handling

- If the main scene preparation pass cannot be found, first infer from candidates that contain `DrawObjectsRenderPass`, output to the final image, or are named Scene/Main/Default; ask the user only if it is still not unique.
- If the final output blit cannot be found, first infer from the end of the render pass chain, or candidates named Final/SSRMerge/Blit; ask the user only if it is still not unique.
- If a custom material lacks SSR outputs, first try to migrate the minimal required logic: color, normal, `outSSRMask`, and the two SSR parameters. Ask whether to import `PhysicallyBased.kzexport` or modify the specified material only when shader structure differs too much or user logic may be overwritten.
- If the SSR result is completely black, first check the relative paths in depth texture, normal texture, camera matrix binding expressions, source pass order, and `SSRMask.r`.
- If reflections are grainy or have holes, prefer enabling `SSR_Erode` first, then adjust roughness and SSR shader parameters.

## Knowledge References

When necessary, use materials in the Knowledge folder to confirm the following knowledge:

- `../00_effects_cookbook_base.md`: common data flow, component roles, and decision strategy for MRT/FBO/full-screen effects.
- `01_SSR_Reference/SSR.frag.glsl`: depth, color, normal, projection, invProjection, and view inputs used by the main SSR algorithm.
- `01_SSR_Reference/PhysicallyBased.frag.glsl`: output conventions for color, normal, SSRMask, and `ScreenSpaceReflectionStrength/Roughness`.
- `01_SSR_Reference/SSRMerge_Blit.frag.glsl`: `USE_SSR` merge logic and input semantics for `Texture0`, `Texture1`, and `SSRMask`.

Confirmed Kanzi mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- `PixelFormat1/2/3` enables additional MRT color targets; the results can only be sources for downstream blit/material input binding expressions and are referenced through `ResultTexture1/2/3`.
- `ClearRenderPass.ClearColor0/1/2/3` clears the corresponding color buffers.
- `ClearRenderPass.ClearDepth` usually uses `1.0`.
