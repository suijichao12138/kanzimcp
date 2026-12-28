# Screen Space Subsurface Scattering (SSS) Recipe

## Purpose

Add screen space subsurface scattering to a Kanzi project. This recipe is intended for skin, jade, wax, translucent plastic, and other materials that need local translucency and softened back/side lighting.

SSS is a concrete example of the `G-buffer preparation + full-screen algorithm + merge` pattern from `../00_effects_cookbook_base.md`: object PBR materials first output scene color, normal, SSS source, SSS control, and depth in the scene pass; the SSS full-screen pass spreads the SSS source in screen space based on normal/depth/mask; finally the merge pass adds the SSS result back to scene color.

The SSS data flow is:

```text
SSS objects material
  -> Scene composition target pass: color + normal + SSS source + SSS control + depth
  -> SSS blit pass: blur/scatter SSS source by normal, depth and control mask
  -> SSS merge blit: composite scene color and SSS result
```

If the visual requirement is only simple back lighting or rim light, prefer implementing local back lighting directly in the target material shader. A separate SSS pass is not always necessary. Use the pass chain in this recipe only when screen-space neighborhood scattering, depth/normal based color bleeding rejection, or unified compositing across multiple objects is required.

## Required Inputs

- Scene color: `CompositionTargetRenderPass.ResultTexture0`
- Scene normal: `CompositionTargetRenderPass.ResultTexture1`
- SSS source: `CompositionTargetRenderPass.ResultTexture2`
- SSS control / radius / mask: `CompositionTargetRenderPass.ResultTexture3`
- Scene depth: `CompositionTargetRenderPass.ResultDepthTexture`
- Object material with SSS output: PBR material or equivalent material that supports `KANZI_SHADER_RECEIVE_SSS`.

## Reference Assets

Reference folder: `SSS_Reference`

- `PhysicallyBased.kzexport`: PBR material import asset with SSS MRT output support.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: shader reference for porting SSS output to another material.
- `SSS.kzexport`: main SSS full-screen material/pass asset.
- `SSS.frag.glsl` / `SSS.vert.glsl`: main SSS shader reference.
- `SSSMerge.kzexport`: final SSS merge material import asset.
- `SSSMerge.frag.glsl` / `SSSMerge.vert.glsl`: SSS merge shader reference.

The reference PBR shader uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_RECEIVE_SSS` | Enables SSS output path in PBR material |
| `KANZI_SHADER_OUTPUT_COLOR` | Outputs scene color |
| `KANZI_SHADER_OUTPUT_NORMAL` | Outputs scene normal |
| `KANZI_SHADER_OUTPUT_SSS_SOURCE_INDEX` | SSS source output location, default `2` |
| `KANZI_SHADER_OUTPUT_SSS_CONTROL_INDEX` | SSS control output location, default `3` |
| `SubsurfaceColor` | Tints SSS source color |
| `SubsurfaceRadius` | RGB scattering radius |
| `SubsurfaceStrength` | SSS mask / intensity |
| `SubsurfaceThickness` | Thickness input for transmittance |
| `SubsurfaceThicknessTexture` | Optional thickness texture |
| `SubsurfaceMaskTexture` | Optional mask texture |

Reference output semantics:

| Output | Result texture | Meaning |
| --- | --- | --- |
| `outColor` | `ResultTexture0` | Scene color |
| `outNormal` | `ResultTexture1` | Scene normal |
| `outSSSSource` | `ResultTexture2` | SSS source color, alpha = SSS mask |
| `outSSSControl` | `ResultTexture3` | RGB radius, alpha = SSS mask |

The reference SSS shader uses:

| SSS material input | Binding source semantics |
| --- | --- |
| `Texture0` | Scene `CompositionTargetRenderPass.ResultTexture2` |
| `Texture1` | Scene `CompositionTargetRenderPass.ResultTexture1` |
| `Texture2` | Scene `CompositionTargetRenderPass.ResultTexture3` |
| `Texture3` | Scene `CompositionTargetRenderPass.ResultDepthTexture` |
| `SSSScale` | Global radius scale |
| `SSSDepthFalloff` | Depth discontinuity rejection |
| `SSSNormalFalloff` | Normal discontinuity rejection |
| `SSSSampleCount` | Number of kernel samples, max 17 in reference shader |

The reference merge shader uses:

| Merge material input | Binding source semantics |
| --- | --- |
| `Texture0` | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` | SSS pass `CompositionTargetRenderPass.ResultTexture0` |
| `SSSCompositeStrength` | Final SSS add strength |
| `SSSApplyGammaCorrection` | Optional gamma correction for SSS color before compositing |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a scene preparation pass that can output color, normal, SSS source, SSS control, and depth. If the current main scene pass, final merge/output pass, object materials that should receive SSS, and SSS reference assets can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing PBR materials and final color grading / blit materials in the project. Use `PhysicallyBased.kzexport` / `SSSMerge.kzexport` as import references, or port the minimum necessary code from reference shaders, only when `KANZI_SHADER_RECEIVE_SSS`, SSS MRT output, or SSS merge logic is missing.

### Default Strategy

- By default, make the main scene pass output `PixelFormat0..3` and `DepthTextureFormat`.
- By default, use `R16G16B16A16_FLOAT` as the conservative HDR/MRT format for `PixelFormat0..3`, or keep the project's existing equivalent HDR format.
- By default, import or reuse `SSS.kzexport` as the SSS main algorithm material.
- By default, import or reuse `SSSMerge.kzexport` as the scene color + SSS result merge material. If the project already has a final color grading pass, port the texture input and strength parameter required by SSS merge into it.
- By default, enable `KANZI_SHADER_RECEIVE_SSS`, `KANZI_SHADER_OUTPUT_COLOR`, and `KANZI_SHADER_OUTPUT_NORMAL` on target PBR materials. If the material lacks SSS macro support, first port the minimum SSS shader logic from the reference PBR, then enable the macros in preprocessor definitions.
- By default, expose `SubsurfaceColor`, `SubsurfaceRadius`, `SubsurfaceStrength`, `SubsurfaceThickness`, and `SSSCompositeStrength` for user adjustment.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The main scene preparation pass cannot be uniquely identified.
- The final output or final color grading blit/pass cannot be uniquely identified.
- The project has multiple candidate PBR materials, and it is unclear which objects should receive SSS.
- A user custom shader must be modified, but its structure differs substantially from the reference `PhysicallyBased`, making the minimum SSS output logic unsafe to migrate automatically.
- The user only needs simple back lighting, and using a separate SSS pass has an obvious performance/quality trade-off.

Do not ask the user only because SSS parameters have adjustable default values. Set the parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass that draws the objects requiring SSS. It is usually a `CompositionTargetRenderPass` containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. If the current main scene renders directly to final output, create or convert it into a preparation pass that outputs the color, normal, SSS source, SSS control, and depth required by SSS.
3. The SSS pass must be placed after the scene preparation pass and before the final merge/output pass.
4. Find the blit or color grading pass that produces the final image. SSS merge must enter the final output chain.

### 2. Configure Object Materials

Enable SSS output on object materials that need to produce SSS. Modify only the `Model3D.Material` that is actually applied to target object nodes. Do not modify unused materials with the same, similar, or reference names.

Prefer using existing PBR materials in the project and set the following macros or equivalent functionality:

- `KANZI_SHADER_OUTPUT_COLOR = 1`
- `KANZI_SHADER_OUTPUT_NORMAL = 1`
- `KANZI_SHADER_RECEIVE_SSS = 1`

If the target PBR material lacks `KANZI_SHADER_RECEIVE_SSS`, `Subsurface*` uniforms, `outSSSSource` / `outSSSControl`, or related shader branches, do not only add macro definitions. First port the minimum shader code required by SSS from `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl` or `PhysicallyBased.kzexport` into the target material, then enable the macros in the material type preprocessor definitions.

After changing material type macros or shader code, immediately run `Sync with Uniforms` for that material type.

Follow the output conventions in `PhysicallyBased.frag.glsl`:

- color is output to `layout(location = KANZI_SHADER_OUTPUT_COLOR_INDEX)`.
- normal is output to `layout(location = KANZI_SHADER_OUTPUT_NORMAL_INDEX)`.
- `outSSSSource` is output to `layout(location = KANZI_SHADER_OUTPUT_SSS_SOURCE_INDEX)`, default location 2.
- `outSSSControl` is output to `layout(location = KANZI_SHADER_OUTPUT_SSS_CONTROL_INDEX)`, default location 3.
- Both `outSSSSource.a` and `outSSSControl.a` should represent the SSS mask.

Agent output note:

```text
SubsurfaceStrength controls how strongly the object participates in SSS; SubsurfaceRadius controls RGB scattering radius; SubsurfaceThickness/ThicknessTexture controls the sense of transmittance. Simple back lighting can be done only in the material and does not necessarily require a full SSS pass.
```

### 3. Configure Scene Preparation Pass

The main scene `CompositionTargetRenderPass` should output the following targets:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Normal | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |
| SSS source | `CompositionTargetRenderPass.PixelFormat2` | `R16G16B16A16_FLOAT` |
| SSS control | `CompositionTargetRenderPass.PixelFormat3` | `R16G16B16A16_FLOAT` |
| Depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor1 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor2 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor3 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearDepth = 1.0`.

`DrawObjectsRenderPass.ObjectSource` must cover the objects that need to output SSS source/control. If only the material is given SSS output but the object is not drawn by this scene pass, subsequent SSS passes will still have no input.

### 4. Configure SSS Pass

Create an `SSS` `CompositionTargetRenderPass` with the following structure:

```text
SSS (CompositionTargetRenderPass)
|- Clear
|- Blit
```

The `SSS` pass outputs the screen-space scattering result:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| SSS result | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

Configure `SSS/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.

`SSS/Blit` uses the SSS main algorithm material imported or reused from `SSS.kzexport`. `SSS/Blit` binds the texture input slots / uniforms actually used by the Blit material; it does not directly set `ResultTextureN` or `ResultDepthTexture`.

Input semantics for `SSS/Blit`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | Scene `CompositionTargetRenderPass.ResultTexture2` |
| `Texture1` | Scene `CompositionTargetRenderPass.ResultTexture1` |
| `Texture2` | Scene `CompositionTargetRenderPass.ResultTexture3` |
| `Texture3` | Scene `CompositionTargetRenderPass.ResultDepthTexture` |
| `SSSScale` | Algorithm material / blit parameter |
| `SSSDepthFalloff` | Algorithm material / blit parameter |
| `SSSNormalFalloff` | Algorithm material / blit parameter |
| `SSSSampleCount` | Algorithm material / blit parameter |

Binding expression paths must be recalculated from the real RenderPass Tree in the current project. The following shows only source property shapes:

```text
SSS source shape: {@<relative path from SSS Blit target to Scene>/CompositionTargetRenderPass.ResultTexture2}
Normal source shape: {@<relative path from SSS Blit target to Scene>/CompositionTargetRenderPass.ResultTexture1}
SSS control shape: {@<relative path from SSS Blit target to Scene>/CompositionTargetRenderPass.ResultTexture3}
Depth source shape: {@<relative path from SSS Blit target to Scene>/CompositionTargetRenderPass.ResultDepthTexture}
```

Confirm first:

1. Which `SSS/Blit` node or material input property is the binding target.
2. The actual hierarchy of the scene preparation `CompositionTargetRenderPass` in the RenderPass Tree.
3. The scene pass executes before `SSS/Blit`.
4. Depth, normal, SSS source/control all come from the same scene / camera / draw objects chain.

### 5. Configure SSS Merge Pass

Find the blit or color grading pass that produces the final image. Prefer identifying it by node name, render pass order, and final output chain. If it still cannot be uniquely identified, ask the user which node is responsible for final output.

Prefer reusing the project's existing final blit material. If it has no SSS merge logic, import `SSSMerge.kzexport` or refer to `SSSMerge.frag.glsl` to port the compositing logic.

The merge material must sample:

| Merge material input | Binding source semantics |
| --- | --- |
| `Texture0` | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` | SSS pass `CompositionTargetRenderPass.ResultTexture0` |
| `SSSCompositeStrength` | Final SSS add strength |
| `SSSApplyGammaCorrection` | Optional, default `0` unless project output requires it |

`SSSMerge.frag.glsl` multiplies the SSS result by `SSSCompositeStrength` and adds it to scene color. The merge pass must sample `SSS/CompositionTargetRenderPass.ResultTexture0`, not incorrectly sample the SSS source/control intermediate buffers.

## Default Parameters

Prefer using the default values included in the imported assets from `SSS_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `SubsurfaceColor` | `(1, 0.35, 0.25, 1)` | Initial skin/warm tint, adjustable per material. |
| `SubsurfaceRadius` | `(2, 1, 0.5)` | RGB scattering radius; red is usually larger. |
| `SubsurfaceStrength` | `0.5` | Strength / mask with which the object participates in SSS. |
| `SubsurfaceThickness` | `0.5` | Default thickness value. |
| `SSSScale` | `1.0` | Global radius scale. |
| `SSSDepthFalloff` | `50.0` | Strength for preventing color bleeding across depth edges. |
| `SSSNormalFalloff` | `8.0` | Strength for preventing color bleeding across normal edges. |
| `SSSSampleCount` | `17` | Maximum 17 in the reference shader. |
| `SSSCompositeStrength` | `1.0` | Final compositing strength. |
| `SSSApplyGammaCorrection` | `0` | By default, do not apply extra gamma correction in SSS merge. |

If the project has a tight performance budget, prefer lowering `SSSSampleCount` or `SSSScale` instead of removing the normal/depth inputs that prevent color bleeding.

## Validation Checklist

After completion, check:

- The Scene pass executes before the SSS pass, and the SSS pass executes before the final merge/output pass.
- The Scene pass has `PixelFormat0..3` and `DepthTextureFormat` enabled.
- `ClearColor0..3` are all set, and `ClearDepth` is `1.0`.
- The object material that receives SSS actually outputs color, normal, SSS source, and SSS control.
- `outSSSSource` outputs to `ResultTexture2`, and `outSSSControl` outputs to `ResultTexture3`, matching the `PixelFormat2/3` semantics.
- `SSS/Blit` `Texture0..3` are bound respectively to SSS source, normal, SSS control, and depth.
- The normal, depth, and SSS source/control used by `SSS/Blit` all come from the same scene / camera / draw objects pass.
- Merge pass `Texture0` references scene color, and `Texture1` references the SSS result, not an incorrect intermediate buffer.
- Every binding expression has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- If the target PBR material did not already support `KANZI_SHADER_RECEIVE_SSS`, the minimum shader logic has first been ported from the reference PBR, then the macro has been enabled in preprocessor definitions, and `Sync with Uniforms` has been run.
- Materials whose shader, uniform, or material type macros were changed have been processed with `Sync with Uniforms`.
- Only materials actually applied to target object nodes were modified. Unused materials with the same or similar names were not modified.
- Only objects with nonzero `SubsurfaceStrength` or SSS mask produce SSS.

## Failure Handling

- If there is no SSS at all, first check whether the target material enables `KANZI_SHADER_RECEIVE_SSS`, whether `Sync with Uniforms` has been run, whether `SubsurfaceStrength` / mask is nonzero, and whether the merge pass samples the SSS result.
- If the SSS pass is fully black, check `ResultTexture2` SSS source, `ResultTexture3` SSS control, depth, and normal bindings.
- If SSS bleeds through object edges or into the background, increase `SSSDepthFalloff` / `SSSNormalFalloff` and confirm that normal/depth come from the same scene pass.
- If SSS is too strong, lower `SubsurfaceStrength`, `SSSScale`, or `SSSCompositeStrength`.
- If SSS is too weak, increase `SubsurfaceStrength`, `SubsurfaceRadius`, `SSSScale`, or confirm that lighting / SSS source is bright enough.
- If the intermediate SSS buffer is correct but the final image has no effect, check whether the merge pass is in the final output chain and samples `SSS/ResultTexture0`.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general data flow for G-buffer preparation, full-screen algorithms, merge, and parameter placement.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass, binding, material modification scope, missing material macro migration, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: section structure and MRT/full-screen/merge validation style for complex render effect recipes.
- `SSS_Reference/PhysicallyBased.kzexport`: PBR material import asset with SSS MRT output support.
- `SSS_Reference/PhysicallyBased.frag.glsl`: output conventions for `KANZI_SHADER_RECEIVE_SSS`, `Subsurface*` uniforms, `outSSSSource`, and `outSSSControl`.
- `SSS_Reference/SSS.frag.glsl`: source, normal, control, depth, and sample kernel used by the SSS main algorithm.
- `SSS_Reference/SSSMerge.frag.glsl`: final composition logic for scene color and SSS result.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.PixelFormat0..3` enables MRT outputs for scene color, normal, SSS source, and SSS control.
- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- `ResultTextureN` and `ResultDepthTexture` can only be sources in binding expressions. They cannot be set directly on object nodes or material default values.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
