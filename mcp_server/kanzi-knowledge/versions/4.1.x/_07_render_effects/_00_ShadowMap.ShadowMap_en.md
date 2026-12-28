# Shadow Map Recipe

## Purpose

Add real-time shadows from a single directional light to a Kanzi project. This recipe applies to projects that use an independent shadow map pass to generate a depth texture from the light direction, and then sample that shadow in scene object PBR materials.

Shadow Map is a concrete example of the `Depth-only Producer + Object Material Sampling` pattern in `../00_effects_cookbook_base.md`: the `Draw ShadowMap` pass generates a depth texture from the light direction; when the main scene pass draws objects, it binds the shadow map and light view-projection matrix to object materials that receive shadows; the final shadow is computed in the object material lighting calculation, so a separate full-screen merge pass is usually not required.

The Shadow Map data flow is:

```text
Shadow caster objects + ShadowCamera
  -> Draw ShadowMap: render light-space depth into ResultDepthTexture
  -> Scene Draw Objects: bind DirectionalShadowMap and DirectionalLightViewProjection
  -> PBR material: sample shadow map while computing directional light
  -> Final output / blit
```

## Required Inputs

- Shadow casters: should be rendered into `Draw ShadowMap`.
- Shadow receivers: scene objects whose material receives directional shadow.
- Shadow camera: orthographic camera aligned with the directional light.
- Directional shadow map: `Draw ShadowMap` pass `CompositionTargetRenderPass.ResultDepthTexture`.
- Directional light view-projection matrix: projection matrix multiplied by camera matrix from the shadow pass draw objects.
- Receiver material with directional shadow support: PBR material or equivalent material that supports `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW`.

## Reference Assets

Reference folder: `ShadowMap_Reference`

- `PhysicallyBasedMaterial.kzexport`: PBR material import asset with directional shadow support.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: shader reference for directional shadow sampling and light-space coordinate generation.

The reference PBR shader uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW` | Enables directional shadow receiving path |
| `DirectionalLightViewProjection` | Light projection matrix multiplied by light camera matrix |
| `DirectionalShadowMap` | `sampler2DShadow` bound to `Draw ShadowMap.ResultDepthTexture` |
| `DirectionalShadowBias[0]` | Bias used when sampling directional shadow |
| `DirectionalShadowSoftness[0]` | Optional softness when `KANZI_SHADER_USE_SHADOW_QUALITY != 0` |
| `KANZI_SHADER_USE_SHADOW_QUALITY` | Shadow sample quality / PCF behavior |

Reference shader semantics:

- `PhysicallyBased.vert.glsl` computes `vDirectionalLightShadowPosition = DirectionalLightViewProjection * positionWorld`.
- `PhysicallyBased.frag.glsl` projects that value into shadow-map UV/depth, samples `DirectionalShadowMap`, and applies the result to the first directional light.

## Agent Decision Policy

### Automatic Judgment

The agent should first check whether the project already has a shadow camera, directional light / shadow pivot, shadow caster object source, main scene pass, final output pass, and PBR material currently in use. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing the project's existing PBR material, scene pass, directional light, and caster/receiver object sources. Only when directional shadow shader logic is missing should it import `PhysicallyBasedMaterial.kzexport`, or migrate the minimal required code by referring to `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`.

### Default Strategy

- Use an orthographic `ShadowCamera` by default to generate the shadow map for a single directional light.
- Use `4096 x 4096` as the default shadow map size; reduce it to `2048 x 2048` when performance or memory is limited.
- By default, `Draw ShadowMap` draws only shadow casters, and does not draw UI/debug/helper objects or objects that do not need to cast shadows.
- Enable `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW = 1` by default on PBR materials that receive shadows.
- Bind `DirectionalShadowMap` to `Draw ShadowMap/CompositionTargetRenderPass.ResultDepthTexture` by default.
- Bind `DirectionalLightViewProjection` by default as the projection matrix multiplied by the camera matrix from `Draw Project Objects` in the shadow pass.
- After modifying material type macros or shader code, `Sync with Uniforms` must be executed.

### Cases Requiring User Confirmation

Ask the user only in the following cases where reliable automatic judgment is impossible:

- The project has multiple directional lights or shadow cameras, and the correct one cannot be determined.
- It is not possible to uniquely determine which objects should cast shadows and which objects should receive shadows.
- The project has multiple main scene pass / viewport / render pass chains, and the shadow cannot be uniquely connected to one of them.
- A user custom shader needs to be modified, but its structure differs significantly from the reference `PhysicallyBased`, making it unsafe to migrate the minimal shadow logic.
- The user requests cascaded shadows, point light shadows, spotlight shadows, or multi-light shadows; these are outside the default scope of this recipe.

Do not ask the user only because shadow bias, softness, or shadow map size are tunable. First complete a verifiable chain with default values, then tell the user which parameters can be adjusted.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene pass and final output pass. Shadow receiving must happen during the object material drawing stage of the main scene pass.
2. Find or create a shadow caster object source. It usually includes opaque scene objects, and excludes UI, debug nodes, helper anchors, or objects that do not need to cast shadows.
3. Find the object materials that receive shadows. Modify only the `Model3D.Material` actually applied to the target object nodes; do not modify unused same-named or similar materials.
4. Confirm that the `Draw ShadowMap` pass executes before the main scene pass.

Pass order must be:

```text
Draw ShadowMap
  -> Scene Draw Objects
  -> Final Output / Blit
```

### 2. Configure Shadow Camera And Pivot

If the project does not have an available shadow camera, create this under `Scene` in the Node Tree:

```text
Scene
|- ShadowPivot (DirectionalLight node)
   |- ShadowCamera (Camera node, alias: ShadowCamera)
```

Default configuration:

| Node / property | Default value |
| --- | --- |
| `ShadowPivot.Node3D.RenderTransformation.Scale` | `(1, 1, 1)` |
| `ShadowPivot.Node3D.RenderTransformation.Rotation` | `(-45, 70, 0)` |
| `ShadowPivot.Node3D.RenderTransformation.Translation` | `(10, 4, -2)` |
| `ShadowCamera.Camera.ZNear` | `0.01` |
| `ShadowCamera.Camera.ZFar` | `220` |
| `ShadowCamera.Camera.ProjectionType` | `Orthographic` |
| `ShadowCamera.Camera.OrthogonalPlaneHeight` | `23` |
| `ShadowCamera.Node3D.RenderTransformation.Translation.z` | `10` |

These defaults are only used to create an initial working shadow range. In an actual project, adjust the `ShadowPivot` transform, `OrthogonalPlaneHeight`, `ZNear`, and `ZFar` according to shadow casters, receivers, and the main camera's visible region. Precision decreases when the shadow range is too large, and shadows are clipped when the range is too small.

### 3. Configure Receiver Materials

Enable directional shadows on object materials that need to receive directional light shadows:

- `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW = 1`

The reference PBR also supports:

- `DirectionalShadowBias[0]`
- `DirectionalShadowSoftness[0]`
- `KANZI_SHADER_USE_SHADOW_QUALITY`

If the target PBR material does not have `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW`, `DirectionalLightViewProjection`, `DirectionalShadowMap`, or related vertex/fragment shader branches, do not only add the macro definition. First refer to `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl` or `PhysicallyBasedMaterial.kzexport`, migrate the minimal shader code required for directional shadows into the target material, and then enable the macro in the material type's preprocessor definitions.

After modifying material type macros or shader code, immediately run `Sync with Uniforms` on that material type.

### 4. Configure Draw ShadowMap Pass

Create a `Draw ShadowMap` `CompositionTargetRenderPass` with this structure:

```text
Draw ShadowMap (CompositionTargetRenderPass)
|- Clear
|- Pipeline State
   |- Draw Project Objects
```

Configure the pass:

| Property | Value |
| --- | --- |
| `CompositionTargetRenderPass.Width` | `4096` by default |
| `CompositionTargetRenderPass.Height` | `4096` by default |
| `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |
| `CompositionTargetRenderPass.DepthCompareFunction` | `LessOrEqual` |

Configure `Clear`:

- `ClearRenderPass.ClearDepth = 1.0`.

Configure `Pipeline State`:

| Pipeline state property | Value |
| --- | --- |
| `PipelineStateRenderPass.CullMode` | `Front` |
| `PipelineStateRenderPass.DepthTestFunction` | `LessOrEqual` |
| `PipelineStateRenderPass.DepthWriteEnabled` | `true` |

Configure `Draw Project Objects`:

| Property | Value |
| --- | --- |
| `DrawObjectsRenderPass.ObjectSource` | shadow caster object source |
| `DrawObjectsRenderPass.Camera` / override camera | `#ShadowCamera` or the actual shadow camera |
| `DrawObjectsRenderPass.FrustumCullingEnabled` | `true` |

`Draw ShadowMap` only needs to output a depth texture. Do not use the shadow map as color `ResultTexture0`; downstream materials should sample `CompositionTargetRenderPass.ResultDepthTexture`.

### 5. Bind Shadow Data In Scene Draw Objects

In the main scene `DrawObjectsRenderPass` responsible for drawing shadow receivers, or on its shadow-receiving material, bind:

| Receiver material input / uniform | Binding source semantics |
| --- | --- |
| `DirectionalShadowMap` | `Draw ShadowMap` `CompositionTargetRenderPass.ResultDepthTexture` |
| `DirectionalLightViewProjection` | Shadow pass projection matrix multiplied by shadow pass camera matrix |
| `DirectionalShadowBias[0]` | Material parameter, default from reference asset or conservative value |
| `DirectionalShadowSoftness[0]` | Optional material parameter when shadow quality supports it |

The binding expression path must be recomputed according to the real RenderPass Tree in the current project. The following only indicates the source property shape:

```text
DirectionalShadowMap source shape:
{@<relative path from Scene Draw Objects / material target to Draw ShadowMap>/CompositionTargetRenderPass.ResultDepthTexture}
```

The source shape of `DirectionalLightViewProjection`:

```text
PROJ = {@<relative path from Scene Draw Objects / material target to Draw Project Objects>/DrawObjectsRenderPass.ProjectionMatrix}
VIEW = {@<relative path from Scene Draw Objects / material target to Draw Project Objects>/DrawObjectsRenderPass.CameraMatrix}
PROJ * VIEW
```

Do not copy any fixed number of `../` segments from this recipe or a reference. First confirm:

1. Which scene `DrawObjectsRenderPass` or material input property is the binding target node.
2. The real hierarchy of `Draw ShadowMap` in the RenderPass Tree.
3. The real hierarchy of `Draw Project Objects` under the shadow pass.
4. `DirectionalShadowMap` and `DirectionalLightViewProjection` come from the same shadow camera / shadow pass.
5. `Draw ShadowMap` is earlier than the scene receiver draw objects in execution order.

## Default Parameters

Prefer using the default values carried by imported assets in `ShadowMap_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| Shadow map size | `4096 x 4096` | Sharp but costly; use `2048 x 2048` when performance is tight. |
| `ShadowCamera.ZNear` | `0.01` | Increase it according to the scene as much as possible to improve depth precision. |
| `ShadowCamera.ZFar` | `220` | Only needs to cover the caster/receiver range; too large a value reduces precision. |
| `ShadowCamera.OrthogonalPlaneHeight` | `23` | Covers the region that needs to produce shadows. |
| `DirectionalShadowBias[0]` | reference default, otherwise `0.001` | Too small can cause acne; too large can cause peter-panning. |
| `DirectionalShadowSoftness[0]` | reference default, otherwise `1.0` | Effective only when supported by shadow quality. |
| `KANZI_SHADER_USE_SHADOW_QUALITY` | project default, otherwise `1` | Higher quality is usually slower. |

## Validation Checklist

After completion, check:

- `Draw ShadowMap` executes before the main scene pass.
- `Draw ShadowMap` has `DepthTextureFormat = D32_SFLOAT` enabled.
- `ClearDepth` is `1.0`.
- The camera of `Draw ShadowMap` is `#ShadowCamera` or the actual shadow camera.
- `Draw Project Objects` only draws shadow casters, and does not include UI/debug/helper objects that should not cast shadows.
- `Pipeline State` has `CullMode = Front`, `DepthTestFunction = LessOrEqual`, and `DepthWriteEnabled = true` set.
- The shadow-receiving material is actually applied to the target object node.
- The shadow-receiving material enables `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW`.
- `DirectionalShadowMap` is bound to `Draw ShadowMap/CompositionTargetRenderPass.ResultDepthTexture`.
- `DirectionalLightViewProjection` uses the projection and camera matrix from the same shadow camera as `DirectionalShadowMap`.
- Every binding expression has been recomputed according to the real target/source hierarchy in the current RenderPass Tree, and no `../` count from the recipe was copied.
- If PBR material shader code or material type macros were modified, `Sync with Uniforms` has been executed.
- Only materials actually used by target receivers were modified; unused same-named or similar materials were not modified.

## Failure Handling

- If there are no shadows at all, first check whether the receiver material enables `KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW`, whether `Sync with Uniforms` was executed, and whether the `DirectionalShadowMap` binding points to `ResultDepthTexture`.
- If the shadow direction is wrong, check `ShadowPivot` rotation, `ShadowCamera` transform, and whether `DirectionalLightViewProjection` comes from the same shadow pass.
- If shadows are clipped, adjust `ShadowCamera.OrthogonalPlaneHeight`, `ZNear` / `ZFar`, and `ShadowPivot` transform.
- If shadows are visibly aliased, increase shadow map size, reduce the orthographic coverage range, or raise `KANZI_SHADER_USE_SHADOW_QUALITY`.
- If there is shadow acne, increase `DirectionalShadowBias[0]` and check whether cull mode is `Front`.
- If shadows float or detach from objects, reduce `DirectionalShadowBias[0]` and confirm that the shadow camera matrix and shadow map come from the same pass.
- If performance is insufficient, prefer reducing shadow map size or shadow quality instead of removing receiver bindings.

## Knowledge References

When necessary, use materials in the Knowledge folder to confirm the following knowledge:

- `../00_effects_cookbook_base.md`: common reasoning for depth producers, object material sampling, pass order, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modification, binding, material modification scope, missing material macro migration, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: recipe chapter structure, binding path recomputation, and validation writing style.
- `ShadowMap_Reference/PhysicallyBased.vert.glsl`: how `DirectionalLightViewProjection` and `vDirectionalLightShadowPosition` are generated.
- `ShadowMap_Reference/PhysicallyBased.frag.glsl`: `DirectionalShadowMap`, `DirectionalShadowBias`, shadow quality, and directional light shadow sampling logic.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- `ResultDepthTexture` can only be a source in a binding expression and must not be copied as a static texture.
- Shadow map final shadow calculation happens in object materials and does not require a separate full-screen merge pass.
- `Sync with Uniforms` must be executed after modifying material type macros or shader code.
