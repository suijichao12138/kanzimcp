# Screen Space Global Illumination (SSGI) Recipe

## Purpose

Add screen-space global diffuse illumination to a Kanzi project. This recipe is suitable for scenes that need to estimate indirect diffuse lighting, local color bleeding, and fill light in dark areas from visible on-screen color.

SSGI is a concrete example of the `G-buffer preparation + full-screen algorithm + filter chain + object material sampling` pattern in `../00_effects_cookbook_base.md`: the scene pass first outputs color, normal, and depth; the SSGI full-screen pass uses depth/color/normal/noise to estimate indirect lighting in screen space; the result is processed by horizontal and vertical blur; finally, the result is bound back to the PBR material as `ScreenSpaceGlobalIlluminationRenderTexture`, sampled by the object material during lighting, and added to diffuse.

The data flow of SSGI is:

```text
Scene objects material
  -> Scene composition target pass: color + normal + depth
  -> Buffer SSGI blit: trace screen-space indirect diffuse
  -> Blur_H blit: horizontal denoise / blur
  -> Blur_V blit: vertical denoise / blur
  -> Scene Draw Objects / PBR material: sample blurred SSGI result
  -> Final output / blit
```

SSGI can only use information visible on screen. It cannot recover off-screen or occluded indirect light. It is suitable as an approximate local diffuse bounce and should not be described as physically complete GI.

## Required Inputs

- Scene color: `Scene` pass `CompositionTargetRenderPass.ResultTexture0`.
- Scene normal: `Scene` pass `CompositionTargetRenderPass.ResultTexture1`.
- Scene depth: `Scene` pass `CompositionTargetRenderPass.ResultDepthTexture`.
- Noise texture: `noiseSSGI.png`, wrap mode should be `Repeat`.
- Camera projection matrix and camera matrix from the `DrawObjectsRenderPass` that renders the same scene.
- Camera near/far plane from the same scene draw objects pass.
- Object PBR material with normal output and SSGI receiving support.

## Reference Assets

Reference folder: `04_SSGI_Reference`

- `PhysicllyBasedMaterial.kzexport`: PBR material import asset with SSGI receiving support. Keep the reference filename spelling if the asset is already named this way.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: shader reference for SSGI receiving and normal output.
- `SSGI Material.kzexport`: main SSGI algorithm material/pass asset.
- `SSGI.frag.glsl` / `SSGI.vert.glsl`: main SSGI shader reference.
- `SSGI_BlurMaterial.kzexport`: SSGI blur material asset.
- `SSGI_Blur.frag.glsl` / `SSGI_Blur.vert.glsl`: blur shader reference.
- `noiseSSGI.png`: tiled noise texture for sample rotation/jitter.

The reference PBR shader uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_OUTPUT_NORMAL` | Enables normal output for scene G-buffer |
| `KANZI_SHADER_RECEIVE_SSGI` | Enables SSGI receiving path in PBR material |
| `ScreenSpaceGlobalIlluminationRenderTexture` | Blurred SSGI result sampled by screen UV |
| `ScreenSpaceGlobalIlluminationStrength` | Final SSGI diffuse contribution strength |
| `ScreenSpaceGlobalIlluminationSaturation` | Saturation multiplier for SSGI color bleeding |

Reference PBR semantics:

- `PhysicallyBased.vert.glsl` outputs `vScreenPosition` when `KANZI_SHADER_RECEIVE_SSGI` participates in `USE_SCREEN_COORD`.
- `PhysicallyBased.frag.glsl` samples `ScreenSpaceGlobalIlluminationRenderTexture` by screen UV and adds it to `color.diffuse`.
- `PhysicallyBased.frag.glsl` outputs `outNormal = vec4(normalData.normal, 1.0)` when `KANZI_SHADER_OUTPUT_NORMAL` is enabled.

The reference SSGI shader uses:

| SSGI material input / uniform | Meaning |
| --- | --- |
| `Texture0` | Scene depth from `Scene.ResultDepthTexture` |
| `Texture1` | Scene color or direct diffuse color from `Scene.ResultTexture0` |
| `Texture2` | World-space normal from `Scene.ResultTexture1` |
| `Texture3` | Tiled noise texture, usually `noiseSSGI.png` |
| `GIRadius` | View-space GI sample radius |
| `GIStrength` | Main SSGI result strength |
| `GIBias` | Bias / minimum distance for samples |
| `GIThickness` | Thickness tolerance for hit validation |
| `UVToViewA` | Projection-derived UV-to-view coefficient |
| `UVToViewB` | Projection-derived UV-to-view coefficient |
| `LinMAD` | Near/far-derived depth linearization coefficient |
| `kzProjectionMatrix` | Scene projection matrix |
| `kzCameraMatrix` | Scene camera matrix |

The reference blur shader uses:

| Blur material input / uniform | Meaning |
| --- | --- |
| `Texture0` | Previous SSGI result |
| `BlurDirection` | Blur step in pixels, e.g. `(15, 0)` or `(0, 15)` |

## Agent Decision Policy

### Automatic Decision

The agent should first check whether the project already has a scene composition target pass, scene draw objects, final output pass, the PBR material that needs to receive SSGI, and the `04_SSGI_Reference` assets. If the current scene pass, target material, and final output chain can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prioritize reusing the project's existing PBR material and scene pass. Import reference assets or refer to shaders to migrate the minimum necessary code only when normal output, SSGI receiving shader logic, the main SSGI material, blur material, or noise texture is missing.

### Default Strategy

- By default, apply SSGI as indirect diffuse received by object materials, not as a final merge blit.
- By default, have the scene pass output color, normal, and sampleable depth.
- By default, use `SSGI Material.kzexport` as the main algorithm material.
- By default, enable both horizontal and vertical `SSGI_BlurMaterial` passes to reduce noise and sampling grain.
- By default, use `noiseSSGI.png` and set its wrap / warp mode to `Repeat`.
- By default, enable `KANZI_SHADER_OUTPUT_NORMAL` and `KANZI_SHADER_RECEIVE_SSGI` on the PBR material that needs to receive SSGI.
- If the target PBR material lacks `KANZI_SHADER_RECEIVE_SSGI` support, first migrate the minimum shader logic from the reference PBR, then add macro definitions and execute `Sync with Uniforms`.

### Cases Requiring User Confirmation

Ask the user only in the following cases where reliable automatic decisions are not possible:

- It is not possible to uniquely determine which pass is the main scene preparation pass.
- It is not possible to uniquely determine which `DrawObjectsRenderPass` provides the scene camera matrix / projection / near-far.
- The project has multiple candidate PBR materials, and it is not possible to determine which objects should receive SSGI.
- The project already has a custom GI, AO, or post-processing chain, and there is a meaningful tradeoff between composing SSGI into object materials or into the final blit.
- A user custom shader must be modified, but its structure differs significantly from the reference `PhysicallyBased`.

Do not ask the user merely because GI radius, strength, blur direction, or saturation are adjustable. Set parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass that draws the objects needing SSGI. Usually it is a `CompositionTargetRenderPass` containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. Confirm that the scene pass can output color, normal, and sampleable depth. If the current main scene draws directly to final output, create or convert it into a preparation pass.
3. The SSGI group must be placed after the scene preparation pass.
4. The scene draw objects receiving SSGI must be able to reference `SSGI/Blur_V.ResultTexture0` in material uniforms.

### 2. Configure Object Materials

Enable SSGI support on the object materials that need to receive SSGI. Modify only the `Model3D.Material` actually applied to the target object node; do not modify same-named, similar, or reference materials that are not used by the target object.

Prefer the project's existing PBR material and set the following macros or equivalent functionality:

- `KANZI_SHADER_OUTPUT_NORMAL = 1`
- `KANZI_SHADER_RECEIVE_SSGI = 1`

If the target PBR material does not have `KANZI_SHADER_RECEIVE_SSGI`, `ScreenSpaceGlobalIlluminationRenderTexture`, `ScreenSpaceGlobalIlluminationStrength`, `ScreenSpaceGlobalIlluminationSaturation`, screen UV logic, or SSGI diffuse accumulation logic, do not only add macro definitions. You must first refer to `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl` or `PhysicllyBasedMaterial.kzexport`, migrate the minimum shader code required by SSGI into the target material, and then enable the macros in the material type preprocessor definitions.

After modifying material type macros or shader code, you must immediately run `Sync with Uniforms` for that material type.

Agent output note:

```text
ScreenSpaceGlobalIlluminationStrength controls the SSGI diffuse contribution strength; ScreenSpaceGlobalIlluminationSaturation controls the saturation of color bleeding. SSGI is a screen-space approximation, so off-screen colors do not participate in the calculation.
```

### 3. Configure Scene Preparation Pass

The main scene `CompositionTargetRenderPass` should output the following targets:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Scene color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` or existing scene format |
| Scene normal | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |
| Scene depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor1 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearDepth = 1.0`.

`DrawObjectsRenderPass.ObjectSource` must cover the objects that need to provide color/normal/depth. If you only add normal output to the material but the objects are not drawn by this scene pass, subsequent SSGI passes still have no input.

### 4. Configure SSGI Group

Create an `SSGI` group with the following structure:

```text
SSGI (Group)
|- Buffer SSGI (CompositionTargetRenderPass)
|  |- Clear
|  |- Blit
|- Blur_H (CompositionTargetRenderPass)
|  |- Clear
|  |- Blit
|- Blur_V (CompositionTargetRenderPass)
   |- Clear
   |- Blit
```

#### Buffer SSGI

`Buffer SSGI` outputs the raw SSGI estimate:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Raw SSGI | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

Configure `Buffer SSGI/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.

`Buffer SSGI/Blit` uses the main SSGI material from `SSGI Material.kzexport`, or a project material with equivalent uniforms.

Input semantics for `Buffer SSGI/Blit`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | Scene `CompositionTargetRenderPass.ResultDepthTexture` |
| `Texture1` | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Texture2` | Scene `CompositionTargetRenderPass.ResultTexture1` |
| `Texture3` | `noiseSSGI.png`, wrap mode `Repeat` |
| `UVToViewA` | Derived from scene projection matrix |
| `UVToViewB` | Derived from scene projection matrix |
| `LinMAD` | Derived from scene near/far plane |
| `kzProjectionMatrix` | Scene projection matrix |
| `kzCameraMatrix` | Scene camera matrix |

`UVToViewA` binding expression shape:

```text
PROJ = {@<relative path from SSGI Blit target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

RETURN = Vector2(0, 0)
RETURN.x = -2.0 * (1.0 / getField(PROJ, 0))
RETURN.y = -2.0 * (1.0 / getField(PROJ, 5))
RETURN
```

`UVToViewB` binding expression shape:

```text
PROJ = {@<relative path from SSGI Blit target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

RETURN = Vector2(0, 0)
RETURN.x = 1.0 / getField(PROJ, 0)
RETURN.y = 1.0 / getField(PROJ, 5)
RETURN
```

`LinMAD` binding expression shape:

```text
NearFar = {@<relative path from SSGI Blit target to Scene Draw Objects>/DrawObjectsRenderPass.NearFarPlane}

RETURN = Vector2(0, 0)
RETURN.x = (NearFar.x - NearFar.y) / (2.0 * NearFar.x * NearFar.y)
RETURN.y = (NearFar.x + NearFar.y) / (2.0 * NearFar.x * NearFar.y)
RETURN
```

Texture source path shapes:

```text
Depth source shape: {@<relative path from SSGI Blit target to Scene>/CompositionTargetRenderPass.ResultDepthTexture}
Color source shape: {@<relative path from SSGI Blit target to Scene>/CompositionTargetRenderPass.ResultTexture0}
Normal source shape: {@<relative path from SSGI Blit target to Scene>/CompositionTargetRenderPass.ResultTexture1}
```

In different projects, the `Scene` pass may be located at different relative levels. You must use the real paths. Do not copy any fixed number of `../` segments from this recipe or from a reference.

You must first confirm:

1. Which `Buffer SSGI/Blit` node, or which material input property on it, is the binding target.
2. The actual level of the scene preparation `CompositionTargetRenderPass` in the RenderPass Tree.
3. The actual level of the `DrawObjectsRenderPass` under that scene pass that generates scene color/depth/normal.
4. Depth, color, normal, projection, camera matrix, and near/far all come from the same scene / camera / draw objects chain.
5. The scene pass is executed before `Buffer SSGI/Blit`.

#### Blur_H

`Blur_H` uses the blur material from `SSGI_BlurMaterial.kzexport`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Buffer SSGI` `CompositionTargetRenderPass.ResultTexture0` |
| `BlurDirection` | `(15, 0)` by default |

#### Blur_V

`Blur_V` uses the same blur material:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Blur_H` `CompositionTargetRenderPass.ResultTexture0` |
| `BlurDirection` | `(0, 15)` by default |

The final result sampled by object materials is `CompositionTargetRenderPass.ResultTexture0` from `Blur_V`, not the raw result from `Buffer SSGI`.

### 5. Bind SSGI Result Back To Scene Materials

Bind the following on the scene `DrawObjectsRenderPass` that receives SSGI or on its PBR material:

| Receiver material input | Binding source semantics |
| --- | --- |
| `ScreenSpaceGlobalIlluminationRenderTexture` | `SSGI/Blur_V` `CompositionTargetRenderPass.ResultTexture0` |
| `ScreenSpaceGlobalIlluminationStrength` | User-facing material parameter |
| `ScreenSpaceGlobalIlluminationSaturation` | User-facing material parameter |

Binding expression paths must be recalculated according to the real RenderPass Tree of the current project. The following only shows the source property shape:

```text
ScreenSpaceGlobalIlluminationRenderTexture source shape:
{@<relative path from receiver material / scene draw objects to SSGI Blur_V>/CompositionTargetRenderPass.ResultTexture0}
```

If the scene pass has already executed before the SSGI group, the SSGI result is usually visible in the next scene draw or in a later receiving pass. Do not let the same `DrawObjectsRenderPass` both generate SSGI input and immediately consume an SSGI result that has not yet been generated within one execution; the producer must run before the consumer.

## Default Parameters

Prefer the default values that come with the imported assets in `04_SSGI_Reference`. If manual creation or parameter completion is needed, use the conservative initial values below:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `GIRadius` | `1.0` | View-space GI sample radius. Too large values easily cause light leaks and noise. |
| `GIStrength` | `1.0` | SSGI pass output strength. |
| `GIBias` | `0.02` | Avoids self-sampling and short-distance false hits. |
| `GIThickness` | `0.25` | Depth mismatch tolerance. |
| `BlurDirection` for `Blur_H` | `(15, 0)` | Horizontal blur. |
| `BlurDirection` for `Blur_V` | `(0, 15)` | Vertical blur. |
| `ScreenSpaceGlobalIlluminationStrength` | `1.0` | Final diffuse contribution in PBR. |
| `ScreenSpaceGlobalIlluminationSaturation` | `1.0` | SSGI color bleeding saturation. |

In reference `SSGI.frag.glsl`, `SSGI_SAMPLE_COUNT` defaults to `16` and `SSGI_MAX_RADIUS_PIXELS` defaults to `192`. If these values need adjustment, modify shader macros or material type preprocessor definitions; after modification, `Sync with Uniforms` must be executed.

## Validation Checklist

Check after completion:

- The Scene pass executes before `Buffer SSGI`, `Buffer SSGI` executes before `Blur_H`, and `Blur_H` executes before `Blur_V`.
- The Scene pass has `PixelFormat0`, `PixelFormat1`, and `DepthTextureFormat` enabled.
- `ClearDepth` is `1.0`.
- The object material receiving SSGI actually outputs color and normal.
- `Texture0/1/2/3` are bound respectively to depth, scene color, normal, and `noiseSSGI.png`.
- `noiseSSGI.png` exists and is set to `Repeat`.
- `UVToViewA`, `UVToViewB`, `LinMAD`, `kzProjectionMatrix`, and `kzCameraMatrix` all come from the same scene / camera / draw objects pass.
- `Texture0` of `Blur_H` references `Buffer SSGI.ResultTexture0`, and `Texture0` of `Blur_V` references `Blur_H.ResultTexture0`.
- `ScreenSpaceGlobalIlluminationRenderTexture` on the receiving material references `Blur_V.ResultTexture0`, not the raw `Buffer SSGI`.
- Every binding expression has been recalculated according to the real target/source levels in the current RenderPass Tree and does not copy the number of `../` segments from this recipe.
- If the target PBR material originally did not support `KANZI_SHADER_RECEIVE_SSGI`, the minimum shader logic has first been migrated from the reference PBR, then the macro has been enabled in preprocessor definitions, and `Sync with Uniforms` has been executed.
- Any material with modified shader, uniform, or material type macros has had `Sync with Uniforms` executed.
- Only the material actually applied to the target object node is modified; unused same-named or similar materials are not modified.

## Failure Handling

- If SSGI has no effect at all, first check whether the scene pass outputs normal and depth, whether `KANZI_SHADER_RECEIVE_SSGI` is enabled, and whether `ScreenSpaceGlobalIlluminationRenderTexture` is bound to `Blur_V.ResultTexture0`.
- If the SSGI result is completely black, check `Texture0` depth, `Texture1` scene color, `Texture2` normal, projection/camera/near-far bindings, and `GIStrength`.
- If the result is very noisy, check whether `noiseSSGI.png` is set to `Repeat`, and confirm that `Blur_H` / `Blur_V` are connected.
- If color bleeding is too strong, lower `GIStrength`, `ScreenSpaceGlobalIlluminationStrength`, or `ScreenSpaceGlobalIlluminationSaturation`.
- If light leaking is obvious, reduce `GIRadius`, increase `GIBias`, or decrease `GIThickness`.
- If obvious screen-space discontinuities appear at edges, remember that SSGI cannot sample off-screen information; reduce strength, increase blur, or avoid using SSGI as the only indirect light source.
- If the SSGI result is delayed by one frame or is not sampled by object materials at all, check producer / consumer pass order and avoid consuming SSGI before it is generated by the same scene draw.

## Knowledge References

When needed, use the materials in the Knowledge folder to confirm the following points:

- `../00_effects_cookbook_base.md`: common reasoning for G-buffer preparation, full-screen algorithm, filter chain, object material sampling, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modifications, bindings, material modification scope, missing material macro migration, and `Sync with Uniforms`.
- `ScreenSpaceReflection(SSR).md`: recipe section structure, binding path recalculation, and validation wording.
- `04_SSGI_Reference/SSGI.frag.glsl`: depth, color, normal, noise, projection, camera, and near/far inputs used by the main SSGI algorithm.
- `04_SSGI_Reference/SSGI_Blur.frag.glsl` / `SSGI_Blur.vert.glsl`: input semantics of `Texture0` and `BlurDirection` in the blur pass.
- `04_SSGI_Reference/PhysicallyBased.frag.glsl`: `KANZI_SHADER_RECEIVE_SSGI`, `ScreenSpaceGlobalIlluminationRenderTexture`, strength / saturation, and diffuse accumulation logic.
- `04_SSGI_Reference/PhysicallyBased.vert.glsl`: screen UV support for `vScreenPosition`.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- `PixelFormat1` enables the normal MRT target, which is later referenced through `ResultTexture1`.
- `ResultTextureN` and `ResultDepthTexture` can only be used as binding expression sources and cannot be copied as static textures.
- The final application of SSGI happens in the object PBR material, so a separate final SSGI merge blit is usually not needed.
- After modifying material type macros or shader code, `Sync with Uniforms` must be executed.
