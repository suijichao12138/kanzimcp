# Volumetric Light Recipe

## Purpose

Add box-based volumetric light to a Kanzi project. This recipe is intended for effects where directional light passing through occluders forms beams, shafts, or locally visible light paths. It is especially suitable for scenes that need volumetric scattering within a specified spatial region while considering both camera-direction occlusion and light-direction occlusion.

Volumetric Light combines `Depth-only Producer + Object Material Sampling` and `Object Material Direct Integration` from `../00_effects_cookbook_base.md`: first generate light-direction shadow depth, then generate camera-direction linear depth. After the main scene draws normal opaque objects, a separate `DrawObjectsRenderPass` draws the light box. The volumetric light material raymarches inside the light box, samples both depth maps to determine occlusion, and adds the scattering result directly into the scene output chain.

The Volumetric Light data flow is:

```text
Opaque scene objects + VLight shadow camera
  -> Draw Projection Light Depth: render directional shadow depth
  -> Draw Opaque Scene Depth: render camera-space linear depth
  -> Draw Scene: render opaque scene objects
  -> V Light Pipeline State + Draw V Light: draw light box and raymarch volumetric light
  -> Final output / blit
```

This approach is not a full-screen blit volumetric light effect. Instead, it uses a light box mesh to constrain the spatial extent of the volumetric light. Larger light boxes, higher shadow maps, and more raymarch steps cost more performance.

## Required Inputs

- Light volume mesh: usually a Box mesh used as the volume bounds.
- VLight tag / object source: only contains light volume objects.
- Opaque object source: opaque scene objects that block light and occlude the volume.
- Directional light shadow camera: orthographic camera aligned to the light direction.
- Directional shadow map: `Draw Projection Light Depth` pass `CompositionTargetRenderPass.ResultDepthTexture`.
- Camera linear depth texture: `Draw Opaque Scene Depth` pass `CompositionTargetRenderPass.ResultTexture0`.
- Volumetric light material inputs: `DirectionalLightViewProjection`, `DirectionalShadowMap`, `LinearDepthTexture`, light uniforms, camera uniforms and volume parameters.
- Main scene pass: renders normal scene objects first, then renders the light volume with dedicated pipeline state.

## Reference Assets

Reference folder: `VolumetricLight_Reference`

- `VolumetricLight.kzexport`: volumetric light box material import asset.
- `VolumetricLight.frag.glsl` / `VolumetricLight.vert.glsl`: volumetric light raymarch shader reference.
- `LinearDepth.kzexport`: linear depth material import asset.
- `LinearDepth.frag.glsl` / `LinearDepth.vert.glsl`: shader reference for camera-space linear depth producer.

The reference linear depth shader writes:

| Output | Meaning |
| --- | --- |
| `outColor.r` | linear depth in `[0, 1]`, computed from `kzCameraMatrix` and `kzCameraNearFarPlane` |
| `outColor.a` | `1.0` |

The reference volumetric light shader uses:

| Volumetric light material input / uniform | Meaning |
| --- | --- |
| `LinearDepthTexture` | Camera-space linear depth from `Draw Opaque Scene Depth` |
| `DirectionalShadowMap` | Depth texture from light-space projection pass |
| `DirectionalLightViewProjection` | Light projection matrix multiplied by light camera matrix |
| `DirectionalShadowBias[0]` | Bias applied when sampling shadow map |
| `DirectionalLightColor[0]` | Light color used for scattering |
| `VolumeColor` | Volume color and alpha multiplier |
| `VolumeDensity` | Medium density |
| `ScatteringIntensity` | Scattering strength |
| `ExtinctionCoefficient` | Transmittance / extinction coefficient |
| `PhaseAnisotropy` | Henyey-Greenstein anisotropy, clamped by shader to `[-0.95, 0.95]` |
| `ShadowStrength` | Shadow mask contribution |
| `BeamDepthBaseline` | Baseline for detecting open beam area from shadow depth |
| `BeamEdgeSoftness` | Softness for beam edge / shadow transition |
| `DepthBias` | Bias for camera depth comparison |
| `DepthFadeDistance` | Soft intersection distance against opaque scene depth |
| `DitherStrength` | Per-pixel raymarch jitter |
| `kzWorldMatrix`, `kzCameraMatrix`, `kzCameraPosition`, `kzCameraNearFarPlane`, `kzViewport` | Built-in transform, camera and viewport uniforms |

Reference shader constants:

| Constant | Value | Notes |
| --- | --- | --- |
| `RaymarchSteps` | `256` | Compile-time constant in `VolumetricLight.frag.glsl`; changing it requires shader edit and `Sync with Uniforms`. |
| `LocalBoxMin` / `LocalBoxMax` | `-0.5` / `0.5` | The Box mesh local bounds expected by the raymarch shader. |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a main scene pass, final output pass, opaque object source / tag, VLight object source / tag, a Box node usable as the light box, and an available directional light or light direction. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing scene passes, opaque tags, final output passes, and directional lights in the project. Import `VolumetricLight.kzexport` / `LinearDepth.kzexport`, or port the minimum necessary logic from the corresponding shaders, only when the volumetric light material or linear depth material is missing.

### Default Strategy

- By default, create a `Draw Projection Light Depth` pass that uses an orthographic `VLight ShadowCamera` to generate directional light shadow depth.
- By default, create a `Draw Opaque Scene Depth` pass that outputs `R32_SFLOAT` camera-space linear depth.
- By default, both depth producers draw only opaque objects and do not include the light box.
- By default, in the main scene pass, draw normal opaque objects first, then draw VLight tag objects through `Draw V Light` under `V Light Pipeline State`.
- By default, the light box uses a Box mesh, `Translation` represents the volumetric light center, and `Render Transformation.Scale` represents the volumetric light extent.
- By default, if the light box is scaled non-uniformly, set scale `Uniform` to `false`.
- By default, use `4096 x 4096` for shadow map size. If performance or memory is constrained, reduce it to `2048 x 2048`.
- By default, bind `DirectionalShadowMap` to the light depth pass `ResultDepthTexture`, and bind `LinearDepthTexture` to the linear depth pass `ResultTexture0`.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The main scene pass or final output pass cannot be uniquely identified.
- The project has multiple camera/scene chains, and it is unclear which one should be used for linear depth.
- The project has multiple directional lights, and it is unclear which light direction the volumetric light should follow.
- It is unclear which objects belong to the opaque depth producer and which objects belong to the VLight volume.
- The user has not specified the light box range, and no uniquely identifiable light volume box exists in the project.
- The project already has transparent objects, shadow passes, or a custom depth flow, and volumetric light draw order has an obvious trade-off.

Do not ask the user only because light color, density, scattering, or shadow map resolution are adjustable. First build a verifiable chain with default values, then mention parameter tuning.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass. It is usually a scene pass containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. Find or create two object sources / tags:
   - `Opaque`: opaque objects in the scene that block volumetric light.
   - `VLight`: contains only volumetric light box objects.
3. Confirm the execution order of `Draw Projection Light Depth`, `Draw Opaque Scene Depth`, the main scene pass, and the final output pass.
4. Confirm that the camera used for linear depth is the same chain as the main scene pass camera, and that `VLight ShadowCamera` and `DirectionalLightViewProjection` use the same light direction.

Pass order must be:

```text
Draw Projection Light Depth
  -> Draw Opaque Scene Depth
  -> Draw Scene / Draw V Light
  -> Final Output
```

### 2. Create And Configure VLight Shadow Camera

If the project has no usable light-direction shadow camera, create the following structure under the scene in the Node Tree:

```text
Scene
|- VLight Shadow Pivot (DirectionalLight node)
   |- VLight ShadowCamera (Camera node)
```

Default configuration:

| Node / property | Default value |
| --- | --- |
| `VLight Shadow Pivot.DirectionalLightColor` | `(0, 0, 0, 0)`, used only for direction and parameters, not as visible main lighting |
| `VLight Shadow Pivot.Node3D.RenderTransformation.Rotation` | `(-25, 80, 0)` |
| `VLight ShadowCamera.Camera.ZNear` | `2` |
| `VLight ShadowCamera.Camera.ZFar` | `300` |
| `VLight ShadowCamera.Camera.ProjectionType` | `Orthographic` |
| `VLight ShadowCamera.Camera.OrthogonalPlaneSize` | `25` |
| `VLight ShadowCamera.Node3D.RenderTransformation.Translation.z` | `60` |

Give this camera a recognizable alias, for example `VLight ShadowCamera`. If the project already has a real directional light and requires the volumetric light to follow it, prefer matching the shadow pivot rotation to the target directional light instead of keeping the default rotation.

### 3. Create And Configure Light Volume

Create or reuse a Box node as the light box:

- The Box mesh / material uses the `VolumetricLightMaterial` imported from `VolumetricLight.kzexport`, or a project material with equivalent uniforms.
- The Box should be added to the `VLight` object source / tag.
- The Box should not be added to the `Opaque` object source / tag, otherwise it will write shadow depth / linear depth and block its own light beam.
- Use the Box node `Render Transformation.Translation` to control the volumetric light center.
- Use `Render Transformation.Scale` to control the volumetric light extent. If X/Y/Z are not equal, set scale `Uniform` to `false`.

Modify only the volumetric light material actually applied to the light box node. Do not modify unused materials with the same/similar names that are not used by the light box, target pass, or current data chain.

### 4. Configure Draw Projection Light Depth

Create a `Draw Projection Light Depth` `CompositionTargetRenderPass` with the following structure:

```text
Draw Projection Light Depth (CompositionTargetRenderPass)
|- Clear
|- Draw Objects
```

Configure the pass:

| Property | Value |
| --- | --- |
| `CompositionTargetRenderPass.Width` | `4096` by default |
| `CompositionTargetRenderPass.Height` | `4096` by default |
| `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |
| Camera / override camera | `#VLight ShadowCamera` or the actual VLight shadow camera |

Configure `Clear`:

- `ClearRenderPass.ClearDepth = 1.0`.

Configure `Draw Objects`:

| Property | Value |
| --- | --- |
| `DrawObjectsRenderPass.ObjectSource` | `Opaque` object source / tag |
| `DrawObjectsRenderPass.Camera` / override camera | `#VLight ShadowCamera` if required by project setup |
| `CullMode` | `Front` |
| `DepthTestFunction` | `LessOrEqual` |
| `DepthWriteEnabled` | `true` |

This pass only needs to produce a sampleable `ResultDepthTexture`. It must draw the opaque objects that block volumetric light and must not draw the VLight light box.

### 5. Configure Draw Opaque Scene Depth

Create a `Draw Opaque Scene Depth` `CompositionTargetRenderPass` with the following structure:

```text
Draw Opaque Scene Depth (CompositionTargetRenderPass)
|- Clear
|- Draw Objects With Material
```

Output configuration:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Linear depth | `CompositionTargetRenderPass.PixelFormat0` | `R32_SFLOAT` |

Configure `Clear`:

- `ClearRenderPass.ClearColor0 = (1, 1, 1, 1)`, indicating far depth when no scene is hit.
- `ClearRenderPass.ClearDepth = 1.0`.

Configure `Draw Objects With Material`:

- `DrawObjectsRenderPass.ObjectSource = Opaque`.
- `DrawObjectsRenderPass.Material = LinearDepthMaterial`, from `LinearDepth.kzexport` or an equivalent material.
- Use the same camera as the main scene pass.

Perspective projection depth itself is nonlinear, and extreme near/far planes reduce the precision of volumetric light / scene intersections. During implementation, set the camera near plane as large as the project can accept, and use the reference `LinearDepth` material to output re-linearized depth.

### 6. Configure Main Scene And VLight Pipeline State

The main scene pass draws normal scene objects first, then draws the light box. A common structure is:

```text
Draw Scene (CompositionTargetRenderPass or output scene pass)
|- Clear
|- Gather Lights
|- Draw Opaque Objects
|- V Light Pipeline State
   |- Draw V Light
```

Normal `Draw Opaque Objects`:

- `DrawObjectsRenderPass.ObjectSource = Opaque` or the project's existing main scene object source.
- Use the project's original scene materials.
- It must execute before `Draw V Light`.

Configure `V Light Pipeline State`:

| Pipeline state property | Value |
| --- | --- |
| `PipelineStateRenderPass.CullMode` | `Front` |
| `PipelineStateRenderPass.DepthTestFunction` | `Always` |
| `PipelineStateRenderPass.DepthWriteEnabled` | `true` |

`CullMode = Front` draws the back faces of the light box, allowing suitable fragments from where the view ray enters the volume when the camera is outside the light box. When the camera is inside the light box, the reference shader starts raymarching from the camera position.

### 7. Configure Draw V Light

`Draw V Light` is a `DrawObjectsRenderPass` inside the main scene pass:

| Property | Value |
| --- | --- |
| `DrawObjectsRenderPass.ObjectSource` | `VLight` tag / object source |
| Light volume material | `VolumetricLight` material from `VolumetricLight.kzexport` or equivalent |
| `DirectionalShadowMap` | Binding to `Draw Projection Light Depth` pass `CompositionTargetRenderPass.ResultDepthTexture` |
| `LinearDepthTexture` | Binding to `Draw Opaque Scene Depth` pass `CompositionTargetRenderPass.ResultTexture0` |
| `DirectionalLightViewProjection` | Binding expression: light pass projection matrix multiplied by light pass camera matrix |

Binding expression paths must be recalculated from the real RenderPass Tree in the current project. The following shows only source property shapes:

```text
DirectionalShadowMap source shape: {@<relative path from Draw V Light / material target to Draw Projection Light Depth>/CompositionTargetRenderPass.ResultDepthTexture}
LinearDepthTexture source shape: {@<relative path from Draw V Light / material target to Draw Opaque Scene Depth>/CompositionTargetRenderPass.ResultTexture0}
```

`DirectionalLightViewProjection` source shape:

```text
PROJ = {@<relative path from Draw V Light / material target to light Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}
VIEW = {@<relative path from Draw V Light / material target to light Draw Objects>/DrawObjectsRenderPass.CameraMatrix}
PROJ * VIEW
```

Do not copy any fixed number of `../` segments from this recipe or the reference. Confirm first:

1. Which `Draw V Light` node or material input property is the binding target.
2. The real hierarchy of `Draw Projection Light Depth` in the RenderPass Tree.
3. The real hierarchy of `Draw Opaque Scene Depth` in the RenderPass Tree.
4. The actual path to the `DrawObjectsRenderPass` that generates projection/camera matrices in the light depth pass.
5. The execution order of shadow depth, linear depth, and main scene pass satisfies the data dependencies.

If the project cannot get matrices from the `DrawObjectsRenderPass` in the light depth pass, it can also bind to an equivalent view/projection source on `VLight ShadowCamera`, but it must ensure that the source uses the same camera as `DirectionalShadowMap`.

## Default Parameters

Prefer using the default values included in the imported assets from `VolumetricLight_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `VolumeColor` | `(1, 0.92, 0.75, 1)` | Warm volumetric light initial value. |
| `VolumeDensity` | `0.03` | Medium density; too large can easily make the whole block white. |
| `ScatteringIntensity` | `1.0` | Scattering strength. |
| `ExtinctionCoefficient` | `0.1` | Light beam attenuation strength along the path. |
| `PhaseAnisotropy` | `0.3` | Positive values favor forward scattering. Recommended range `[-0.5, 0.8]`. |
| `ShadowStrength` | `1.0` | Strength of beam occlusion formed with the shadow map. |
| `BeamDepthBaseline` | `0.0` | Shadow depth baseline for the beam mask. |
| `BeamEdgeSoftness` | `0.01` | Beam edge softening. |
| `DepthBias` | `0.0` | Camera-direction depth comparison bias. |
| `DepthFadeDistance` | `0.02` | Softening distance at intersections with opaque objects. |
| `DitherStrength` | `0.5` | Reduces raymarch banding. |
| `DirectionalShadowBias[0]` | `0.001` | Shadow map sampling bias. |

`RaymarchSteps` in the reference `VolumetricLight.frag.glsl` is the constant `256`. To adjust the sample count, modify shader code. After modifying the shader, always run `Sync with Uniforms`.

## Validation Checklist

After completion, check:

- Pass order is `Draw Projection Light Depth -> Draw Opaque Scene Depth -> Draw Scene / Draw V Light -> Final Output`.
- `Draw Projection Light Depth` `DepthTextureFormat` is `D32_SFLOAT`, and it outputs `ResultDepthTexture`.
- `Draw Projection Light Depth` uses `VLight ShadowCamera` or an equivalent light camera.
- `Draw Projection Light Depth/Draw Objects` draws only opaque blockers and does not draw the VLight light box.
- `Draw Opaque Scene Depth` `PixelFormat0` is `R32_SFLOAT` or an equivalent high-precision format.
- `Draw Opaque Scene Depth/Clear` `ClearColor0` is `(1, 1, 1, 1)`, and `ClearDepth` is `1.0`.
- `Draw Opaque Scene Depth/Draw Objects With Material` uses `LinearDepthMaterial` and draws only opaque scene objects.
- The light box has been added to the `VLight` tag / object source and excluded from opaque depth producers.
- The light box `Render Transformation.Scale` controls the volumetric light extent. For non-uniform scaling, `Uniform = false`.
- The `VolumetricLight` material is actually applied to the light box node. Unused similar materials were not modified.
- `DirectionalShadowMap` binding points to `Draw Projection Light Depth/CompositionTargetRenderPass.ResultDepthTexture`.
- `LinearDepthTexture` binding points to `Draw Opaque Scene Depth/CompositionTargetRenderPass.ResultTexture0`.
- `DirectionalLightViewProjection` uses the projection and camera matrix from the same light camera as `DirectionalShadowMap`.
- Every binding expression has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- `V Light Pipeline State` is placed after normal scene objects, and `Draw V Light` is placed under that pipeline state.
- `V Light Pipeline State` has `CullMode = Front`, `DepthTestFunction = Always`, and `DepthWriteEnabled = true`, or a clear alternative has been chosen according to the project's transparent object strategy.
- If shader code, uniforms, or material type macros of `VolumetricLight` or `LinearDepth` were changed, `Sync with Uniforms` has been run.

## Failure Handling

- If no volumetric light is visible at all, first check whether the light box is in the camera view, whether it is included in the `VLight` object source, whether `Draw V Light` executes, whether the material is applied to the light box, and whether `VolumeDensity` / `VolumeColor.a` / `ScatteringIntensity` is nonzero.
- If beams are not occluded by objects, check `DirectionalShadowMap` binding, `DirectionalLightViewProjection` matrix source, whether the light depth pass draws opaque blockers, `ShadowStrength`, and `DirectionalShadowBias[0]`.
- If beams are incorrectly clipped by scene objects or break through geometry, check `LinearDepthTexture` binding, opaque/VLight tag separation, `DepthFadeDistance`, `DepthBias`, and camera near/far.
- If beam position does not match the directional light, check `VLight Shadow Pivot` rotation, `VLight ShadowCamera` transform, and whether `DirectionalLightDirection[0]` comes from the same directional light.
- If beam edges are too hard, increase `BeamEdgeSoftness` or `DepthFadeDistance`.
- If the image has visible banding, increase `DitherStrength`, or keep a high `RaymarchSteps` value if performance allows.
- If performance is insufficient, prefer reducing the light box extent, lowering shadow map size, or reducing `RaymarchSteps` in the shader. Lowering `RaymarchSteps` is a shader modification and must be followed by `Sync with Uniforms`.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general reasoning for depth producers, object material sampling, pass order, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modification, binding, material modification scope, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: recipe section structure, binding path recalculation, and validation writing style.
- `VolumetricLight_Reference/VolumetricLight.frag.glsl`: raymarching, shadow map sampling, linear depth comparison, phase function, and volumetric light parameters.
- `VolumetricLight_Reference/VolumetricLight.vert.glsl`: light box world position and directional light direction varying.
- `VolumetricLight_Reference/LinearDepth.frag.glsl`: normalized linear depth output logic.
- `VolumetricLight_Reference/LinearDepth.vert.glsl`: world position output for the depth pass.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`, suitable as the light-space shadow map for volumetric light.
- `CompositionTargetRenderPass.PixelFormat0` can be used as a camera linear depth render target and provided to subsequent material bindings through `ResultTexture0`.
- `ResultTexture0` and `ResultDepthTexture` can only be sources in binding expressions. They cannot be copied as static textures.
- The light box approach draws a volume mesh through `DrawObjectsRenderPass` and does not need a separate full-screen volumetric light blit.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
