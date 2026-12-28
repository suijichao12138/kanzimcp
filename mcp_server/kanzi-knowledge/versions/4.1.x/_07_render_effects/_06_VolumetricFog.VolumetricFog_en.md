# Volumetric Fog Recipe

## Purpose

Add box-based volumetric fog to a Kanzi project. This recipe is intended for diffuse fog over medium or large areas, localized fog volumes, fog regions that the camera can enter, and fog effects that need soft intersections based on scene depth.

Volumetric Fog combines `Depth-only Producer + Object Material Sampling` and `Object Material Direct Integration` from `../00_effects_cookbook_base.md`: first output linear depth with an independent pass, then draw the fog box in the main scene pass through a separate `DrawObjectsRenderPass`. The fog material samples linear depth, noise, camera parameters, and directional light parameters, raymarches inside the fog box volume, and composites directly into the scene output chain.

The Volumetric Fog data flow is:

```text
Opaque scene objects
  -> Linear Depth pass: render linear depth of opaque scene
  -> Main scene pass: render normal scene objects
  -> Fog pipeline state + Draw Fog: draw fog box with Fog material, sample LinearDepthTexture
  -> Final output / blit: output scene with fog
```

This approach is not a full-screen blit fog effect. Instead, it uses a fog box mesh to define the spatial extent of the fog. Larger fog boxes and more raymarch steps cost more performance. For large-scale global fog or simple distance fog, first consider a lighter material or post-processing approach.

## Required Inputs

- Fog volume mesh: usually a Box mesh used as the fog bounds.
- Fog tag / object source: separates fog volume objects from normal opaque objects.
- Opaque object source: objects that should write linear depth and occlude fog.
- Linear depth texture: `Linear Depth` pass `CompositionTargetRenderPass.ResultTexture0`.
- Fog material inputs: `LinearDepthTexture`, `NoiseTexture`, camera uniforms, light uniforms, fog parameters.
- Main scene pass: renders normal scene objects first, then renders fog volume with dedicated pipeline state.

## Reference Assets

Reference folder: `VolumetricFog_Reference`

- `Fog.kzexport`: fog box material import asset.
- `Fog.frag.glsl` / `Fog.vert.glsl`: fog raymarch shader reference.
- `LinearDepth.kzexport`: linear depth material import asset.
- `LinearDepth.frag.glsl` / `LinearDepth.vert.glsl`: shader reference for linear depth producer.
- `PhysicallyBased.kzexport`: PBR material reference for normal opaque scene objects.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: reference PBR shader.

The reference linear depth shader writes normalized camera-space depth:

| Output | Meaning |
| --- | --- |
| `outColor.r` | linear depth in `[0, 1]`, computed from `kzCameraMatrix` and `kzCameraNearFarPlane` |
| `outColor.a` | `1.0` |

The reference fog shader uses:

| Fog material input / uniform | Meaning |
| --- | --- |
| `LinearDepthTexture` | Linear depth texture from `Linear Depth` pass |
| `NoiseTexture` | Noise texture for fog density variation |
| `NoiseTexturend_Tilling` | Noise tiling; keep the reference spelling when using the reference material |
| `WindDir` | Wind direction used to scroll noise over `Time0` |
| `FogColor` | Fog color and alpha |
| `FogDensity` | Density multiplier |
| `DitherValue` | Dither jitter strength for raymarch steps |
| `DepthBias` | Bias for comparing fog sample depth with scene depth |
| `FogDepthOffset` | Offset applied to fog sample depth before depth fade |
| `SoftDepthFadeDistance` | Soft intersection distance against opaque scene depth |
| `BackLightIntensity` | Directional back-light contribution |
| `BackLightPower` | Back-light falloff exponent |
| `EdgeSoftness` | Soft fade near fog box boundaries |
| `EdgeNoiseStrength` | Noise contribution to edge fade |
| `DirectionalLightColor[0]` / `DirectionalLightDirection[0]` | Directional light data |
| `kzWorldMatrix`, `kzCameraMatrix`, `kzCameraPosition`, `kzCameraNearFarPlane`, `kzViewport` | Built-in transform, camera and viewport uniforms |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a main scene pass, opaque object source / tag, fog object source / tag, final output pass, and a Box node that can be used as the fog box. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing scene passes, final output passes, opaque tags, and fog tags in the project. Import `LinearDepth.kzexport` / `Fog.kzexport`, or port the minimum necessary logic from the corresponding shaders, only when the project lacks a linear depth material or fog material.

### Default Strategy

- By default, create an independent `Linear Depth` `CompositionTargetRenderPass` that outputs `R32_SFLOAT` linear depth.
- By default, let the `Linear Depth` pass draw only opaque objects that do not include the fog tag.
- By default, in the main scene pass, draw normal scene objects first, then draw fog tag objects through `Draw Fog` under `Fog Pipeline State`.
- By default, the fog box uses a Box mesh, `Translation` represents the fog center, and `Render Transformation.Scale` represents the fog extent.
- By default, if the fog box is scaled non-uniformly, set scale `Uniform` to `false` and control fog box size with X/Y/Z separately.
- By default, bind `LinearDepthTexture` to `CompositionTargetRenderPass.ResultTexture0` from the `Linear Depth` pass.
- By default, use the parameters included in the reference `Fog` material. If parameters need to be filled manually, use the Default Parameters in this recipe.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The main scene pass or final output pass cannot be uniquely identified.
- The project has multiple camera/scene chains, and it is unclear which one should be used for linear depth and the fog box.
- It is unclear which objects belong to the opaque depth producer and which objects belong to the fog volume.
- The project already has transparent objects, post-processing, or a custom depth flow, and fog draw order has an obvious trade-off.
- The user has not specified the fog box range, and no uniquely identifiable fog box exists in the project.

Do not ask the user only because fog color, density, or noise parameters are adjustable. First build a verifiable chain with default values, then mention parameter tuning.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass. It is usually a scene pass containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. Find or create two object sources / tags:
   - `Opaque`: opaque scene objects that do not include the fog volume, used for linear depth and normal scene rendering.
   - `Fog`: contains only the fog box object, used by `Draw Fog`.
3. Confirm that the linear depth pass, main scene pass, and final output pass use the same camera chain. Fog depth comparison depends on consistent camera near/far, camera matrix, and screen UV.
4. Pass order must be `Linear Depth -> Main Scene -> Final Output`.

### 2. Create And Configure Fog Volume

Create or reuse a Box node as the fog box:

- The Box mesh / material uses the Fog material imported from `Fog.kzexport`, or a project material with equivalent uniforms.
- The Box should be added to the `Fog` object source / tag.
- The Box should not be added to the `Opaque` object source / tag, otherwise it will write linear depth and occlude its own fog effect.
- Use the Box node `Render Transformation.Translation` to control the fog center.
- Use `Render Transformation.Scale` to control the fog extent. If X/Y/Z are not equal, set scale `Uniform` to `false`.
- The fog box size should cover the region where volumetric fog is needed. The camera can be inside the fog box; in that case, the fog shader raymarches from the camera position.

The Fog material `LinearDepthTexture` should use a binding expression that points to `CompositionTargetRenderPass.ResultTexture0` from the `Linear Depth` pass. Do not copy `ResultTexture0` as a static texture, and do not copy the relative path from the reference.

Path shape example; the actual number of `../` segments must be recalculated from the current RenderPass Tree:

```text
LinearDepthTexture source shape: {@<relative path from Fog material / Draw Fog target to Linear Depth>/CompositionTargetRenderPass.ResultTexture0}
```

### 3. Configure Linear Depth Pass

Create a `Linear Depth` `CompositionTargetRenderPass` with the following structure:

```text
Linear Depth (CompositionTargetRenderPass)
|- Clear
|- Draw Objects With Material
```

The `Linear Depth` pass outputs:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Linear depth | `CompositionTargetRenderPass.PixelFormat0` | `R32_SFLOAT` |

Configure `Clear`:

- `ClearRenderPass.ClearColor0 = (1, 1, 1, 1)`, indicating far depth when no scene is hit.
- `ClearRenderPass.ClearDepth = 1.0`.

Configure `Draw Objects With Material`:

- `DrawObjectsRenderPass.ObjectSource = Opaque`, meaning the opaque object set that does not include the fog volume.
- `DrawObjectsRenderPass.Material = LinearDepthMaterial`, from `LinearDepth.kzexport` or an equivalent material.
- Use the same camera as the main scene pass.

Perspective projection depth itself is nonlinear, and extreme near/far planes reduce usable precision. During implementation, set the camera near plane as large as the project can accept, and use the reference `LinearDepth` material to output re-linearized depth instead of directly sampling hardware depth.

### 4. Configure Main Scene Pass

The main scene pass draws normal scene objects first, then draws the fog box. A common structure is:

```text
Draw Scene (CompositionTargetRenderPass or output scene pass)
|- Clear
|- Gather Lights
|  |- Draw Objects
|  |- Fog Pipeline State
|     |- Draw Fog
```

Normal `Draw Objects`:

- `DrawObjectsRenderPass.ObjectSource = Opaque` or the project's existing main scene object source.
- Use the project's original PBR / scene materials.
- It must execute before `Draw Fog`.

If the main scene pass outputs to a later final blit, keep the existing output chain. There is no need to create an additional full-screen fog merge pass. The Fog material `outColor` should be composited into the current scene color through transparent blending or the project's material state.

### 5. Configure Fog Pipeline State

Add `Fog Pipeline State` after normal object drawing in the main scene pass, and place `Draw Fog` under it:

| Pipeline state property | Value |
| --- | --- |
| `PipelineStateRenderPass.CullMode` | `Front` |
| `PipelineStateRenderPass.DepthTestFunction` | `Always` |
| `PipelineStateRenderPass.DepthWriteEnabled` | `true` |

`CullMode = Front` draws the back faces of the fog box, allowing suitable fragments from where the view ray enters the volume when the camera is outside the fog box. When the camera is inside the fog box, the reference shader starts raymarching from the camera position.

If the project's existing transparent object sorting or depth-write strategy conflicts with this configuration, first keep fog rendering after normal opaque scene objects and validate the final image. If necessary, ask the user to confirm the draw order between transparent objects and fog.

### 6. Configure Draw Fog

`Draw Fog` is a `DrawObjectsRenderPass` inside the main scene pass:

| Property | Value |
| --- | --- |
| `DrawObjectsRenderPass.ObjectSource` | `Fog` tag / fog object source |
| Fog box material | `Fog` material from `Fog.kzexport` or equivalent |
| `LinearDepthTexture` | Binding to `Linear Depth` pass `CompositionTargetRenderPass.ResultTexture0` |
| `NoiseTexture` | Project noise texture or reference material default |

Confirm first:

1. `Draw Fog` draws only the fog volume and does not draw normal scene objects.
2. The Fog material is actually applied to the fog box node.
3. The `LinearDepthTexture` binding source uses the same camera chain as the main scene pass.
4. The `Linear Depth` pass executes before `Draw Fog`.
5. `NoiseTexture` exists. If the reference asset does not automatically bring in a noise resource, bind an existing project noise texture or ask the user which texture to use.

## Default Parameters

Prefer using the default values included in the imported assets from `VolumetricFog_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `FogColor` | `(0.65, 0.75, 0.85, 0.5)` | Cool, light fog color, adjustable by scene art direction. |
| `FogDensity` | `0.15` | Fog density; values that are too high will obscure the scene. |
| `NoiseTexturend_Tilling` | `(1, 1)` | The reference shader uses this spelling; do not rename it casually when migrating. |
| `WindDir` | `(0.05, 0, 0.02)` | Noise scrolling direction and speed. |
| `DitherValue` | `0.5` | Reduces raymarch banding. |
| `DepthBias` | `0.0` | Depth comparison bias. |
| `FogDepthOffset` | `0.0` | Fog sample depth offset. |
| `SoftDepthFadeDistance` | `0.02` | Softening distance where fog intersects opaque objects. |
| `BackLightIntensity` | `0.5` | Directional back-light intensity. |
| `BackLightPower` | `4.0` | Back-light tightening exponent. |
| `EdgeSoftness` | `0.1` | Fog box edge softening. |
| `EdgeNoiseStrength` | `0.05` | Edge noise strength. |

`RaymarchSteps` in the reference `Fog.frag.glsl` is the constant `64`. To adjust the sample count, modify shader code. After modifying the shader, always run `Sync with Uniforms`.

## Validation Checklist

After completion, check:

- Pass order is `Linear Depth -> Draw Scene / Draw Fog -> Final Output`.
- `Linear Depth` pass `PixelFormat0` is `R32_SFLOAT` or an equivalent single-channel high-precision format.
- `Linear Depth/Clear` `ClearColor0` is `(1, 1, 1, 1)`, and `ClearDepth` is `1.0`.
- `Linear Depth/Draw Objects With Material` draws only opaque scene objects and does not draw the fog box.
- The fog box has been added to the `Fog` tag / object source and excluded from the opaque depth producer.
- The fog box `Render Transformation.Scale` controls the fog extent. For non-uniform scaling, `Uniform = false`.
- The Fog material is actually applied to the fog box node. Unused similar materials were not modified.
- `LinearDepthTexture` binding points to `Linear Depth/CompositionTargetRenderPass.ResultTexture0`, with the relative path recalculated from the current RenderPass Tree.
- The `Linear Depth` pass, main scene pass, and fog material use the same camera / near-far / viewport chain.
- `Fog Pipeline State` is placed after normal scene objects, and `Draw Fog` is placed under that pipeline state.
- `Fog Pipeline State` has `CullMode = Front`, `DepthTestFunction = Always`, and `DepthWriteEnabled = true`, or a clear alternative has been chosen according to the project's transparent object strategy.
- `NoiseTexture`, directional light data, and fog parameters all exist or keep the reference asset defaults.
- If shader code, uniforms, or material type macros of `Fog` or `LinearDepth` were changed, `Sync with Uniforms` has been run.

## Failure Handling

- If no fog is visible at all, first check whether the fog box is in the camera view, whether it is included in the `Fog` object source, whether `Draw Fog` executes, whether the Fog material is applied to the fog box, and whether `FogDensity` / `FogColor.a` is nonzero.
- If fog is incorrectly occluded by normal objects or breaks through geometry, check `LinearDepthTexture` binding, opaque/fog tag separation, `SoftDepthFadeDistance`, `DepthBias`, and camera near/far.
- If the fog box boundary is very hard, increase `EdgeSoftness`, or lower `EdgeNoiseStrength` before fine-tuning.
- If the fog/scene intersection has visible banding, increase `DitherValue`, adjust `SoftDepthFadeDistance`, and confirm that linear depth uses `R32_SFLOAT`.
- If fog is unstable as the camera moves, confirm that the `Linear Depth` pass and main scene pass use the same camera, and that `kzViewport` matches the viewport used to sample `LinearDepthTexture`.
- If performance is insufficient, prefer reducing fog box extent, lowering fog coverage, or reducing `RaymarchSteps` in the shader. Lowering `RaymarchSteps` is a shader modification and must be followed by `Sync with Uniforms`.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general reasoning for depth producers, object material sampling, pass order, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modification, binding, material modification scope, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: recipe section structure, binding path recalculation, and validation writing style.
- `VolumetricFog_Reference/Fog.frag.glsl`: fog raymarch, linear depth comparison, noise, edge fade, and back light parameters.
- `VolumetricFog_Reference/Fog.vert.glsl`: fog box world position and direction light varying.
- `VolumetricFog_Reference/LinearDepth.frag.glsl`: normalized linear depth output logic.
- `VolumetricFog_Reference/LinearDepth.vert.glsl`: world position output for the depth pass.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.PixelFormat0` can be used as a linear depth render target and provided to subsequent material bindings through `ResultTexture0`.
- `ResultTexture0` can only be a source in binding expressions. It cannot be copied as a static texture.
- The fog box approach draws a volume mesh through `DrawObjectsRenderPass` and does not need a separate full-screen fog blit.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
