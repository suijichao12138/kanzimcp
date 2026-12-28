# SSAO HB Recipe

## Purpose

Add horizon-based screen space ambient occlusion to a Kanzi project. This recipe is intended for projects that need to generate an AO buffer from the main scene depth, then let object PBR materials sample the AO result during shading.

SSAO HB combines `G-buffer preparation + full-screen algorithm` and `Object Material Direct Integration` from `../00_effects_cookbook_base.md`: first generate sampleable depth with a depth producer pass, then generate an AO texture with a full-screen `BlitRenderPass`, and finally let subsequent object materials sample the AO result. Objects that receive SSAO must be drawn after the AO result has been generated.

The SSAO HB data flow is:

```text
Depth / scene preparation pass: depth
  -> SSAO HB blit pass: compute AO from depth and camera projection data
  -> AO receiving Draw Objects pass: expose AO texture to object material
  -> Object PBR material: sample OcclusionRenderTexture by screen UV while drawing final shaded objects
```

## Required Inputs

- Scene depth: `CompositionTargetRenderPass.ResultDepthTexture`
- Camera projection data from the depth producer `DrawObjectsRenderPass`.
- Camera near/far plane from the same depth producer `DrawObjectsRenderPass`.
- Noise / rotation texture for the SSAO sampling shader: bound to `Texture1`.
- Object material that receives SSAO: a PBR material or equivalent material with screen coordinate support and AO sampling logic.

## Reference Assets

Reference folder: `01_SSAO HB_Reference`

- `SSAO_HB.kzexport`: SSAO HB main algorithm material import asset.
- `SSAO_HB.frag.glsl` / `SSAO_HB.vert.glsl`: main SSAO HB shader reference.
- `PhysicallyBased.kzexport`: PBR material import asset with `KANZI_SHADER_RECEIVE_SSAO` support.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: PBR material reference with `KANZI_SHADER_RECEIVE_SSAO` support.

The reference SSAO shader uses:

| Shader input | Meaning |
| --- | --- |
| `Texture0` | Scene depth texture from `CompositionTargetRenderPass.ResultDepthTexture` |
| `Texture1` | Tileable noise / random rotation texture |
| `AORadius` | View-space AO radius |
| `AOStrength` | AO intensity applied in the SSAO algorithm |
| `FocalLen` | `vec2(projection[0][0], projection[1][1])` |
| `UVToViewA` | UV-to-view reconstruction scale |
| `UVToViewB` | UV-to-view reconstruction offset |
| `LinMAD` | Depth linearization parameters derived from near/far |

The reference PBR shader uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_RECEIVE_SSAO` | Enables screen-space AO sampling in PBR material |
| `OcclusionRenderTexture` | AO texture sampled by screen UV |
| `OcclusionRenderStrength` | Per-object or material-level SSAO strength |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a preparation `CompositionTargetRenderPass` that produces sampleable depth and a later main `DrawObjectsRenderPass` that receives SSAO. If the depth producer pass, AO consumer draw pass, object materials that should receive SSAO, and SSAO main algorithm material can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing PBR materials and scene passes in the project. Use `PhysicallyBased.kzexport` as an import reference, or port the minimum necessary code from the `PhysicallyBased` shader in `01_SSAO HB_Reference`, only when `KANZI_SHADER_RECEIVE_SSAO`, screen coordinates, or `OcclusionRenderTexture` sampling logic is missing.

### Default Strategy

- By default, import or reuse `SSAO_HB.kzexport` as the SSAO main algorithm material. Refer to `SSAO_HB.frag.glsl` / `SSAO_HB.vert.glsl` only when migrating the logic into an existing project material.
- By default, set the depth producer `CompositionTargetRenderPass.DepthTextureFormat = D32_SFLOAT`.
- By default, set `Buffer_AO` `CompositionTargetRenderPass.PixelFormat0 = R16_SFLOAT`, because object materials consume only the `.r` channel of the AO result. Use a two-channel format only if the second debug/helper channel from the shader output must be preserved.
- By default, enable `KANZI_SHADER_RECEIVE_SSAO` on object PBR materials that should receive SSAO. After changing macros or shader code, always run `Sync with Uniforms`.
- By default, expose `OcclusionRenderStrength` for object or material adjustment. If the user does not specify a value, start with `1.0`.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The depth / scene preparation pass cannot be uniquely identified.
- The project has multiple candidate `DrawObjectsRenderPass` nodes, and it is unclear which one produces SSAO depth and which one draws SSAO receiving objects after SSAO.
- The project has multiple candidate PBR materials, and it is unclear which objects should receive SSAO.
- The project has no available noise texture, and the current toolchain cannot create or import the tileable noise texture required by SSAO.
- The task requires substantial rewriting of a user custom shader instead of importing `PhysicallyBased.kzexport` or porting the minimum SSAO receiving logic.

Do not ask the user only because the default values of `AORadius`, `AOStrength`, or `OcclusionRenderStrength` are adjustable. Set the parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the preparation render pass that generates SSAO depth. It is usually a `CompositionTargetRenderPass` that contains `Clear`, `Gather Lights`, and `Draw Objects`, or a depth-only producer.
2. Find the object drawing pass that receives SSAO. This pass must execute after the `SSAO_HB` pass. Do not let the same `DrawObjectsRenderPass` both produce SSAO depth and consume the SSAO result in the same draw.
3. If the project has only one scene pass that renders directly to the final output, split out an earlier depth preparation pass or place the final shaded draw pass after SSAO HB.
4. Confirm that the `DrawObjectsRenderPass` that produces depth, projection matrix, and near/far plane belongs to the same scene / camera chain. Do not mix matrices from another camera or another scene pass.

### 2. Configure Object Materials

Enable SSAO sampling on object materials that need to receive SSAO. Modify only the `Model3D.Material` that is actually applied to target object nodes. Do not modify unused materials with the same or similar names.

Prefer using existing PBR materials in the project and set the following macro or equivalent functionality:

- `KANZI_SHADER_RECEIVE_SSAO = 1`

After changing material type macros or shader code, immediately run `Sync with Uniforms` for that material type.

If an existing object material lacks SSAO receiving logic, prefer using `PhysicallyBased.kzexport` as an importable reference material. Refer to `PhysicallyBased.frag.glsl` and `PhysicallyBased.vert.glsl` to add only the minimum necessary logic only when the user asks to keep the existing custom material or when migration into the existing material is required.

Follow the receiving conventions in `PhysicallyBased.kzexport` or `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`:

- `USE_SCREEN_COORD` is enabled when `KANZI_SHADER_RECEIVE_SSAO` is enabled.
- The vertex shader outputs `vScreenPosition`.
- The fragment shader samples `OcclusionRenderTexture` through `getScreenUV()`.
- `AmbientOcclusion()` blends SSAO by using `OcclusionRenderStrength`:

```text
AO *= 1.0 - (1.0 - texture(OcclusionRenderTexture, getScreenUV()).r) * OcclusionRenderStrength;
```

Material uniform bindings should point to the actual usage location:

| Material uniform | Binding source |
| --- | --- |
| `OcclusionRenderStrength` | `{./OcclusionRenderStrength}` or material default |
| `OcclusionRenderTexture` | `{##RenderPass/OcclusionRenderTexture}` |

Agent output note:

```text
OcclusionRenderStrength controls how strongly the object receives SSAO. Recommended range is [0, 1]; larger values produce stronger occlusion.
```

### 3. Configure Scene Preparation Pass

The depth producer `CompositionTargetRenderPass` must generate sampleable depth:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Scene color | `CompositionTargetRenderPass.PixelFormat0` | keep existing if this pass also outputs color |
| Scene depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` if the pass has a color target and the value is missing.
- `ClearRenderPass.ClearDepth = 1.0`.

If an existing preparation pass already outputs `ResultDepthTexture` correctly, do not create a duplicate depth pass just for SSAO. Create or adjust the producer only when the existing depth cannot be bound, comes from the wrong camera, or executes later than the SSAO HB pass.

### 4. Configure SSAO HB Pass

Create an `SSAO_HB` group with the following structure:

```text
SSAO_HB (Group)
|- Buffer_AO (CompositionTargetRenderPass)
   |- Clear
   |- Blit AO
```

`Buffer_AO` outputs the SSAO main algorithm result:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| AO result | `CompositionTargetRenderPass.PixelFormat0` | `R16_SFLOAT` |

Configure `Clear` under `Buffer_AO`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`, completing color0 clear according to RenderPass constraints.
- The SSAO shader should overwrite the full-screen output. Do not rely on the clear value to represent final no occlusion.

`Blit AO` uses the SSAO HB main algorithm material imported or reused from `SSAO_HB.kzexport`. Refer to `SSAO_HB.frag.glsl` / `SSAO_HB.vert.glsl` only when migrating to an existing project material. `Blit AO` binds the texture input slots / uniforms actually used by the Blit material; it does not directly set `ResultTextureN` or `ResultDepthTexture`. `ResultDepthTexture` appears only in the source path of a binding expression.

Input semantics for `Blit AO`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | Scene `CompositionTargetRenderPass.ResultDepthTexture` |
| `Texture1` input slot / uniform | Tileable noise / random rotation texture |
| `FocalLen` | Depth producer `DrawObjectsRenderPass.ProjectionMatrix` fields 0 and 5 |
| `UVToViewA` | Derived from scene projection matrix |
| `UVToViewB` | Derived from scene projection matrix |
| `LinMAD` | Derived from depth producer `DrawObjectsRenderPass.NearFarPlane` |
| `AORadius` | Algorithm material / blit parameter |
| `AOStrength` | Algorithm material / blit parameter |

Binding expression paths must be recalculated from the real RenderPass Tree in the current project. The expressions below show only the source property shape and cannot be copied with the same number of `../` segments.

Confirm first:

1. Which `Blit AO` node or material input property is the binding target.
2. The actual hierarchy of the depth producer `CompositionTargetRenderPass` in the RenderPass Tree.
3. The actual hierarchy of the `DrawObjectsRenderPass` under that producer pass that generates depth, projection, and near/far.
4. How many `../` segments are needed from the `Blit AO` target node to the common parent of the scene source node.
5. The depth producer pass executes before `Blit AO`.

Texture source path shape example; the actual number of `../` segments must be recalculated:

```text
Depth source shape: {@<relative path from Blit AO target to Scene>/CompositionTargetRenderPass.ResultDepthTexture}
```

`FocalLen` binding expression shape:

```text
PROJ = {@<relative path from Blit AO target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

RETURN = Vector2(0, 0)

RETURN.x = getField(PROJ, 0)
RETURN.y = getField(PROJ, 5)

RETURN
```

`UVToViewA` binding expression shape:

```text
PROJ = {@<relative path from Blit AO target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

RETURN = Vector2(0, 0)

RETURN.x = -2.0 * (1.0 / getField(PROJ, 0))
RETURN.y = -2.0 * (1.0 / getField(PROJ, 5))

RETURN
```

`UVToViewB` binding expression shape:

```text
PROJ = {@<relative path from Blit AO target to Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

RETURN = Vector2(0, 0)

RETURN.x = 1.0 / getField(PROJ, 0)
RETURN.y = 1.0 / getField(PROJ, 5)

RETURN
```

`LinMAD` binding expression shape:

```text
NearFar = {@<relative path from Blit AO target to Scene Draw Objects>/DrawObjectsRenderPass.NearFarPlane}

RETURN = Vector2(0, 0)

RETURN.x = (NearFar.x - NearFar.y) / (2.0 * NearFar.x * NearFar.y)
RETURN.y = (NearFar.x + NearFar.y) / (2.0 * NearFar.x * NearFar.y)

RETURN
```

The `Scene` pass can be at different relative levels in different projects, so always use the real path. Do not copy any fixed hierarchy from this recipe or the reference.

### 5. Expose AO Result To Object Rendering

The SSAO HB result is usually consumed directly by object materials, not composited through a final merge pass. Find the `DrawObjectsRenderPass` that draws SSAO receiving objects after `SSAO_HB`, and expose the `OcclusionRenderTexture` property required by the material uniform on that pass or on an explicit render pass receiving node.

The binding source for `OcclusionRenderTexture` is `CompositionTargetRenderPass.ResultTexture0` from `SSAO_HB/Buffer_AO`. The path must be recalculated from the node where the receiving property is located.

Path shape example:

```text
OcclusionRenderTexture source shape: {@<relative path from receiving Draw Objects / render pass property to SSAO_HB/Buffer_AO>/CompositionTargetRenderPass.ResultTexture0}
```

The object material `OcclusionRenderTexture` uniform binding should point to `##RenderPass/OcclusionRenderTexture` or an explicit render pass source. Do not set `CompositionTargetRenderPass.ResultTexture0` directly on an object node or material default value.

## Default Parameters

Prefer using the default values already present in the reference shader / material. If parameters need to be created or filled manually, use the following conservative initial values to avoid interrupting the user for parameter choices:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `OcclusionRenderStrength` | `1.0` | Strength with which objects receive SSAO. Recommended range `[0, 1]`. |
| `AORadius` | `1.0` | View-space AO radius. Lower it if the image looks too dirty or the occlusion is too broad. |
| `AOStrength` | `1.0` | SSAO main algorithm strength. Lower it if the image is too dark. |
| `Texture1` noise texture | existing tileable noise texture | The reference shader computes `NoiseScale` assuming a 16x16 tile. |

If the project has a tight performance budget, prefer lowering `SSAO_SAMPLE_DIRECTIONS`, `SSAO_SAMPLE_COUNT`, or `SSAO_SAMPLE_MAX_RADIUS` in the shader macros instead of changing the data chain.

## Validation Checklist

After completion, check:

- The depth producer pass executes before the `SSAO_HB` pass, and the object drawing pass that receives SSAO executes after the `SSAO_HB` pass.
- The depth producer pass has `DepthTextureFormat` enabled and can be bound by `Blit AO` through `CompositionTargetRenderPass.ResultDepthTexture`.
- `ClearDepth` is `1.0`.
- `Buffer_AO` has `PixelFormat0` enabled, and `ClearColor0` is set.
- `Blit AO` `Texture0` is bound to the correct scene depth, and `Texture1` is bound to a valid noise texture.
- `FocalLen`, `UVToViewA`, `UVToViewB`, and `LinMAD` all come from the same depth producer / camera / draw objects pass.
- Every binding expression for `Blit AO` and `OcclusionRenderTexture` has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- The object material that receives SSAO actually enables `KANZI_SHADER_RECEIVE_SSAO` or equivalent logic.
- Materials whose shader, uniform, or material type macros were changed have been processed with `Sync with Uniforms`.
- Only materials actually applied to target object nodes were modified. Unused materials with the same or similar names were not modified.
- The object material `OcclusionRenderTexture` uniform binding points to `##RenderPass/OcclusionRenderTexture` or an explicit render pass source.
- `OcclusionRenderStrength` is exposed on the material, object node, or parent node so the user can adjust it.

## Failure Handling

- If no depth preparation pass is found, first choose among candidates that contain `DrawObjectsRenderPass`, enable `DepthTextureFormat`, or are named Scene/Main/Depth/Preparation. Ask the user only if the result is still not unique.
- If the SSAO result is fully white or has no visible effect, first check `OcclusionRenderStrength`, whether the object material enables `KANZI_SHADER_RECEIVE_SSAO`, and whether the object material is really bound to `##RenderPass/OcclusionRenderTexture`.
- If the SSAO result is fully black, first check the depth texture binding, `LinMAD` near/far, projection matrix binding, and `AOStrength`.
- If occlusion shifts with the camera or objects, first check that depth, projection matrix, and near/far come from the same `DrawObjectsRenderPass` and camera.
- If the image has obvious repeated noise or streaks, check whether `Texture1` noise texture is valid and tileable, and whether sample count / radius is too high.
- If only some objects receive SSAO, check whether those objects use the actual material with SSAO enabled, and whether the `DrawObjectsRenderPass` that draws them exposes `OcclusionRenderTexture`.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general data flow for MRT/FBO/full-screen effects, object material direct integration, and parameter placement.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass, binding, material modification scope, and `Sync with Uniforms`.
- `01_SSAO HB_Reference/SSAO_HB.kzexport`: SSAO HB main algorithm material import asset.
- `01_SSAO HB_Reference/SSAO_HB.frag.glsl`: depth, noise, projection-derived parameters, and near/far linearization inputs used by the SSAO HB main algorithm.
- `01_SSAO HB_Reference/PhysicallyBased.kzexport`: PBR material import asset with `KANZI_SHADER_RECEIVE_SSAO` support.
- `01_SSAO HB_Reference/PhysicallyBased.frag.glsl`: receiving logic for `KANZI_SHADER_RECEIVE_SSAO`, `OcclusionRenderTexture`, `OcclusionRenderStrength`, and `getScreenUV()`.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- The texture input slot / material uniform of a `BlitRenderPass` is the consumer. `ResultDepthTexture` and `ResultTexture0` can only be sources in binding expressions.
- When an object material consumes a render pass property, the material type binding should point to `##RenderPass` or an explicit render pass source.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
