# Screen Space Refraction Recipe

## Purpose

Add screen space refraction to a Kanzi project. This recipe is intended for glass, transparent plastic, crystal, transparent covers, water, and similar effects that need to refract the on-screen background while adding transparent surface color, Fresnel reflection, and SSR-like reflection.

The Refraction described here is SSR refraction. It is a complex example of the `G-buffer preparation + full-screen algorithm + merge` pattern from `../00_effects_cookbook_base.md`: first draw opaque and transparent scenes separately; the opaque scene can first complete SSR to produce a reflected background; the transparent scene outputs transparent surface color, normal, depth, and refraction parameters; the SSR Refraction pass computes refraction from the opaque background and transparent G-buffer; the Transparent SSR pass computes Fresnel reflection for transparent surfaces; finally the Refraction Merge pass composites refraction, transparent reflection, and transparent surface color.

The Refraction data flow is:

```text
Opaque objects material
  -> Opaque Scene: color + normal + SSRMask + depth
  -> Opaque SSR: resolved opaque background with reflection
Transparent / glass material
  -> Transparent Scene: surface color + normal + SSRMask + refraction params + depth
  -> SSR Refraction blit: refract opaque resolved background through transparent surface
  -> Transparent SSR blit: trace Fresnel reflection for transparent surface
  -> Refraction Merge blit: composite refraction + reflection + transparent surface
  -> Final output / blit
```

Screen space refraction can sample only existing on-screen background. It cannot reconstruct off-screen content or content hidden behind transparent objects. Transparent refractive objects usually also have strong Fresnel reflection, so this recipe uses transparent SSR by default.

## Required Inputs

- Opaque scene resolved color: `Opaque SSR` `CompositionTargetRenderPass.ResultTexture0`, or opaque scene color if SSR is disabled.
- Opaque scene depth: `Opaque Scene` `CompositionTargetRenderPass.ResultDepthTexture`.
- Transparent scene color: `Transparent Scene` `CompositionTargetRenderPass.ResultTexture0`.
- Transparent normal: `Transparent Scene` `CompositionTargetRenderPass.ResultTexture1`.
- Transparent depth: `Transparent Scene` `CompositionTargetRenderPass.ResultDepthTexture`.
- Transparent refraction params: `Transparent Scene` `CompositionTargetRenderPass.ResultTexture3`.
- Camera matrices from the `DrawObjectsRenderPass` that renders the same scene.
- Separate object sources / tags for opaque and transparent objects.

## Reference Assets

Reference folder: `Refraction_Reference`

- `PhysicallyBased_GlassMaterial.kzexport`: glass PBR material reference with transparent SSR refraction outputs.
- `PhysicallyBased_glass.frag.glsl` / `PhysicallyBased_glass.vert.glsl`: shader reference for transparent color, normal, SSR mask and refraction parameter outputs.
- `SSR Refract Material.kzexport`: main screen-space refraction material/pass asset.
- `SSR Refract.frag.glsl` / `SSR Refract.vert.glsl`: refraction algorithm shader reference.
- `FresnelSSRMaterial.kzexport`: transparent Fresnel SSR material/pass asset.
- `FresnelSSR.frag.glsl` / `FresnelSSR.vert.glsl`: transparent reflection shader reference.
- `RefractionMergeMaterial.kzexport`: final refraction merge material asset.
- `RefractionMerge.frag.glsl` / `RefractionMerge.vert.glsl`: merge shader reference.

The reference glass PBR shader uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_OUTPUT_NORMAL` | Enables transparent normal output |
| `KANZI_SHADER_RECEIVE_SSR_BLIT` | Enables SSR reflection mask output at location 2 |
| `KANZI_SHADER_RECEIVE_SSR_REFRACTI_BLIT` | Enables refraction parameter output at location 3; keep this reference spelling |
| `ScreenSpaceRefractionStrength` | Refraction strength / mask |
| `ScreenSpaceRefractionIor` | Index of refraction |
| `ScreenSpaceRefractionThickness` | Approximate transparent thickness |
| `ScreenSpaceRefractionAbsorptionDistance` | Absorption distance used by refraction shader |

Reference glass output semantics:

| Output | Result texture | Meaning |
| --- | --- | --- |
| `outColor` | `ResultTexture0` | Transparent surface color |
| `outNormal` | `ResultTexture1` | Transparent surface normal |
| `outSSRMask` | `ResultTexture2` | Transparent SSR reflection strength / roughness |
| `outRefractionMask` | `ResultTexture3` | Refraction strength, IOR, thickness and absorption distance |

`outRefractionMask` packs:

| Channel | Meaning |
| --- | --- |
| `r` | `ScreenSpaceRefractionStrength` clamped to `[0, 1]` |
| `g` | normalized IOR between `SSR_REFRACTI_MIN_IOR` and `SSR_REFRACTI_MAX_IOR` |
| `b` | normalized thickness |
| `a` | normalized absorption distance |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has opaque object source / tag, transparent object source / tag, opaque scene pass, transparent scene pass, SSR group / opaque SSR result, final output pass, and the target glass material. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing PBR glass materials, the opaque SSR chain, and the final output pass. Import reference assets or port the minimum necessary shader code only when transparent refraction output, SSR Refract, FresnelSSR, or RefractionMerge logic is missing.

### Default Strategy

- By default, treat scene objects without a transparent tag as opaque, and include only objects that need refraction / transparent reflection in the transparent tag.
- By default, draw the opaque scene first, then execute opaque SSR, and use the opaque SSR result as the refraction background.
- By default, transparent objects use `PhysicallyBased_GlassMaterial.kzexport` or a project material with equivalent MRT outputs.
- By default, the transparent scene outputs `ResultTexture0/1/2/3` and `ResultDepthTexture`.
- By default, enable the three subsequent passes: `SSR Refraction`, `Transparent SSR`, and `Refraction Merge`.
- By default, transparent normals are not encoded, so `TransparentNormalEncoded = 0`. If the project uses `[0, 1]` encoded normals, set it to `1`.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- It is unclear which objects are opaque and which are transparent.
- It is unclear which opaque SSR result should be used as the refraction background.
- The project has multiple transparent/glass materials, and it is unclear which objects should produce refraction.
- The user explicitly asks not to use transparent SSR / Fresnel and wants pure refraction only.
- A user custom shader must be modified, but its structure differs substantially from the reference `PhysicallyBased_glass`.

Do not ask the user only because Fresnel, IOR, thickness, absorption, or merge weights are adjustable. Set the parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find or create opaque and transparent object sources / tags. The opaque producer must not contain transparent refractive objects, and the transparent producer should draw only objects that need refraction / transparent reflection.
2. Find the opaque scene preparation pass and confirm that it can output color, normal, SSRMask, and depth.
3. Find the opaque SSR resolved result. If the project already uses the SSR recipe, reuse its final opaque result. If SSR does not exist, opaque scene color can be used as the refraction background, but the transparent reflection effect will be limited.
4. Find the transparent object drawing pass and confirm that it can output transparent color, normal, refraction params, and depth.
5. Confirm that camera / projection / view matrices come from the same scene camera chain.

Recommended pass order:

```text
Opaque Group / Opaque Scene
  -> Opaque SSR
  -> Transparent Group / Transparent Scene
  -> SSR Refraction
  -> Transparent SSR
  -> Refraction Merge
  -> Final Output
```

### 2. Configure Transparent Glass Materials

Enable transparent refraction output on transparent object materials that need to produce refraction. Modify only the `Model3D.Material` that is actually applied to target object nodes. Do not modify unused materials with the same, similar, or reference names.

Prefer using an existing glass PBR material in the project and set the following macros or equivalent functionality:

- `KANZI_SHADER_OUTPUT_NORMAL = 1`
- `KANZI_SHADER_RECEIVE_SSR_BLIT = 1` if transparent Fresnel SSR is enabled
- `KANZI_SHADER_RECEIVE_SSR_REFRACTI_BLIT = 1`

Follow the output conventions in `PhysicallyBased_glass.frag.glsl`:

- color is output to `layout(location = KANZI_SHADER_OUTPUT_COLOR_INDEX)`.
- normal is output to `layout(location = KANZI_SHADER_OUTPUT_NORMAL_INDEX)`.
- SSR reflection mask is output to `layout(location = 2)`.
- refraction params are output to `layout(location = 3)`.

If the target PBR material lacks `KANZI_SHADER_RECEIVE_SSR_REFRACTI_BLIT`, `ScreenSpaceRefraction*` uniforms, `outRefractionMask`, or the related shader branches, do not only add macro definitions. First port the minimum shader code required for refraction from `PhysicallyBased_glass.frag.glsl` / `PhysicallyBased_glass.vert.glsl` or `PhysicallyBased_GlassMaterial.kzexport` into the target material, then enable the macros in the material type preprocessor definitions.

After changing material type macros or shader code, immediately run `Sync with Uniforms` for that material type.

Agent output note:

```text
ScreenSpaceRefractionStrength controls refraction strength; ScreenSpaceRefractionIor controls refraction offset; ScreenSpaceRefractionThickness and ScreenSpaceRefractionAbsorptionDistance control thickness and absorption color effects.
```

### 3. Configure Opaque Group

`Opaque Group` generates the opaque background and optional opaque SSR:

```text
Opaque Group
|- Opaque Scene
|- SSR Group
|- Opaque SSR
```

`Opaque Scene` should output the following targets:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Opaque color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Opaque normal | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |
| Opaque SSRMask | `CompositionTargetRenderPass.PixelFormat2` | `R16G16B16A16_FLOAT` |
| Opaque depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Opaque SSR can be configured directly by following `../01_Reflections/ScreenSpaceReflection(SSR).md`. The `Opaque SSR` output should be an opaque background with SSR reflection, and subsequent `SSR Refract` samples it through `Texture0` by default.

If opaque SSR is not enabled, `SSR Refract.Texture0` can bind to `Opaque Scene.ResultTexture0`, but the recipe output should mention that the transparent background will not include opaque SSR reflection.

### 4. Configure Transparent Group

`Transparent Group` draws the G-buffer for transparent refractive objects:

```text
Transparent Group
|- Transparent Scene
```

`Transparent Scene` should output the following targets:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Transparent surface color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Transparent normal | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |
| Transparent SSRMask | `CompositionTargetRenderPass.PixelFormat2` | `R16G16B16A16_FLOAT` |
| Refraction params | `CompositionTargetRenderPass.PixelFormat3` | `R16G16B16A16_FLOAT` |
| Transparent depth | `CompositionTargetRenderPass.DepthTextureFormat` | `D32_SFLOAT` |

Configure clear:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor1 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor2 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor3 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearDepth = 1.0`.

`Transparent Scene` `DrawObjectsRenderPass.ObjectSource` should include only the transparent tag / object source. Do not draw opaque objects into the transparent scene.

### 5. Configure SSR Refraction Pass

Create an `SSR Refraction` group:

```text
SSR Refraction (Group)
|- Buffer SSR Refract (CompositionTargetRenderPass)
   |- Clear
   |- Blit
```

`Buffer SSR Refract` outputs the refracted background:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Refracted background | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

`Buffer SSR Refract/Blit` uses the material from `SSR Refract Material.kzexport`, or a project material with equivalent uniforms.

Input semantics:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | Opaque resolved color: `Opaque SSR.ResultTexture0`, or `Opaque Scene.ResultTexture0` when opaque SSR is disabled |
| `Texture1` | `Opaque Scene.ResultDepthTexture` |
| `Texture2` | `Transparent Scene.ResultDepthTexture` |
| `Texture3` | `Transparent Scene.ResultTexture1` |
| `Texture4` | `Transparent Scene.ResultTexture3` |
| `projection` | Opaque scene `DrawObjectsRenderPass.ProjectionMatrix` |
| `invProjection` | `inverse(Opaque scene DrawObjectsRenderPass.ProjectionMatrix)` |
| `view` | Opaque scene `DrawObjectsRenderPass.CameraMatrix` |
| `TransparentNormalEncoded` | `0` by default |
| `DepthRejectStart` / `DepthRejectEnd` | Refraction depth validity range |
| `AbsorptionColor` / `AbsorptionStrength` | Absorption tint controls |

Binding expression paths must be recalculated from the real RenderPass Tree in the current project. The following shows only source property shapes:

```text
Opaque resolved color source shape: {@<relative path from SSR Refract Blit to Opaque SSR>/CompositionTargetRenderPass.ResultTexture0}
Opaque depth source shape: {@<relative path from SSR Refract Blit to Opaque Scene>/CompositionTargetRenderPass.ResultDepthTexture}
Transparent depth source shape: {@<relative path from SSR Refract Blit to Transparent Scene>/CompositionTargetRenderPass.ResultDepthTexture}
Transparent normal source shape: {@<relative path from SSR Refract Blit to Transparent Scene>/CompositionTargetRenderPass.ResultTexture1}
Refraction params source shape: {@<relative path from SSR Refract Blit to Transparent Scene>/CompositionTargetRenderPass.ResultTexture3}
```

Matrix binding shape:

```text
PROJECTION = {@<relative path from SSR Refract Blit to Opaque Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}
PROJECTION
```

```text
PROJECTION = {@<relative path from SSR Refract Blit to Opaque Scene Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}
inverse(PROJECTION)
```

```text
VIEW = {@<relative path from SSR Refract Blit to Opaque Scene Draw Objects>/DrawObjectsRenderPass.CameraMatrix}
VIEW
```

Confirm that opaque depth, transparent depth, transparent normal, refraction params, and camera matrices come from the same camera / viewport chain.

### 6. Configure Transparent SSR Pass

Create a `Transparent SSR` `CompositionTargetRenderPass`:

```text
Transparent SSR (CompositionTargetRenderPass)
|- Clear
|- Blit
```

`Transparent SSR/Blit` uses the material from `FresnelSSRMaterial.kzexport`, or a project material with equivalent uniforms.

Input semantics:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Opaque Scene.ResultDepthTexture` |
| `Texture1` | `Opaque Scene.ResultTexture0` or opaque resolved color if desired |
| `Texture2` | `Transparent Scene.ResultTexture1` |
| `Texture3` | `Transparent Scene.ResultDepthTexture` |
| `projection` | Opaque scene `DrawObjectsRenderPass.ProjectionMatrix` |
| `invProjection` | `inverse(Opaque scene DrawObjectsRenderPass.ProjectionMatrix)` |
| `view` | Opaque scene `DrawObjectsRenderPass.CameraMatrix` |

Default parameters:

| Parameter | Initial value |
| --- | --- |
| `FresnelBias` | `0.1` |
| `FresnelPower` | `2.0` |
| `HitThreshold` | `0.1` |
| `MaxRayDistance` | `200.0` |
| `ReflectionStrength` | `1.0` |
| `TransparentNormalEncoded` | `0` |

`Transparent SSR` outputs alpha as the reflection weight. The later merge controls final reflection contribution through `ReflectionWeight`.

### 7. Configure Refraction Merge Pass

Create a `Refraction Merge` `CompositionTargetRenderPass` or final merge blit. `Refraction Merge` must execute after `SSR Refraction` and `Transparent SSR`.

`Refraction Merge` uses the material from `RefractionMergeMaterial.kzexport`, or a project material with equivalent texture inputs.

Input semantics:

| Merge material input | Binding source semantics |
| --- | --- |
| `Texture0` | `SSR Refraction/Buffer SSR Refract.ResultTexture0` |
| `Texture1` | `Transparent SSR.ResultTexture0` |
| `Texture2` | `Transparent Scene.ResultTexture0` |
| `RefractionWeight` | Merge parameter |
| `ReflectionWeight` | Merge parameter |
| `SurfaceWeight` | Merge parameter |

Default merge parameters:

| Parameter | Initial value |
| --- | --- |
| `RefractionWeight` | `1.0` |
| `ReflectionWeight` | `1.0` |
| `SurfaceWeight` | `0.8` |

Final output / final blit should sample `Refraction Merge.ResultTexture0`. Do not incorrectly output the intermediate result from `SSR Refraction` or `Transparent SSR` directly.

## Default Parameters

Prefer using the default values included in the imported assets from `Refraction_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `ScreenSpaceRefractionStrength` | `0.7` | Object refraction strength. Recommended range `[0, 1]`. |
| `ScreenSpaceRefractionIor` | `1.45` | Approximate glass value; the reference shader supports roughly `[1.0, 2.5]`. |
| `ScreenSpaceRefractionThickness` | `20.0` | Larger thickness produces a more visible refraction offset. |
| `ScreenSpaceRefractionAbsorptionDistance` | `4.0` | Smaller values produce stronger absorption. |
| `AbsorptionColor` | `(0.85, 0.95, 1.0)` | Slight cool glass tint. |
| `AbsorptionStrength` | `0.5` | Absorption blend strength. |
| `DepthRejectStart` | `0.01` | Depth mismatch at which the refracted target begins to fade out. |
| `DepthRejectEnd` | `0.1` | Depth mismatch at which the refracted target is fully rejected. |
| `TransparentNormalEncoded` | `0` | Use `0` when normals are already in `[-1, 1]` space; use `1` for encoded normals. |

## Validation Checklist

After completion, check:

- Pass order is `Opaque Scene -> Opaque SSR -> Transparent Scene -> SSR Refraction -> Transparent SSR -> Refraction Merge -> Final Output`.
- Opaque and transparent object sources / tags are separated correctly.
- Opaque Scene has color, normal, SSRMask, and depth outputs enabled.
- Transparent Scene has color, normal, SSRMask, refraction params, and depth outputs enabled.
- The glass material actually outputs `ResultTexture3` refraction params; `layout(location = 3)` does not conflict with SSRMask `layout(location = 2)`.
- `SSR Refract.Texture0..4` are bound respectively to opaque resolved color, opaque depth, transparent depth, transparent normal, and transparent refraction params.
- `Transparent SSR.Texture0..3` are bound respectively to opaque depth, opaque color, transparent normal, and transparent depth.
- `projection`, `invProjection`, and `view` come from the same opaque scene camera / draw objects pass.
- `Refraction Merge.Texture0/1/2` are bound respectively to the refraction result, transparent SSR result, and transparent surface color.
- Final output / final blit samples `Refraction Merge.ResultTexture0`.
- Every binding expression has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- If the target glass PBR material did not already support `KANZI_SHADER_RECEIVE_SSR_REFRACTI_BLIT`, the minimum shader logic has first been ported from the reference PBR, then the macro has been enabled in preprocessor definitions, and `Sync with Uniforms` has been run.
- Materials whose shader, uniform, or material type macros were changed have been processed with `Sync with Uniforms`.
- Only materials actually applied to target transparent object nodes were modified. Unused materials with the same or similar names were not modified.

## Failure Handling

- If there is no refraction at all, first check the transparent object source, glass material macros, `ResultTexture3` refraction params, `SSR Refract.Texture4` binding, and `RefractionWeight`.
- If the refraction background is wrong, check whether `SSR Refract.Texture0` is bound to opaque resolved color instead of the transparent scene or final output.
- If refraction breaks through geometry or samples the wrong depth, check that opaque depth, transparent depth, projection / invProjection / view come from the same camera chain, and adjust `DepthRejectStart/End`.
- If transparent objects have refraction but no reflection, check the `Transparent SSR` pass, Fresnel parameters, and `ReflectionWeight`.
- If transparent surface color is too strong or too weak, adjust `SurfaceWeight` and confirm that `Transparent Scene.ResultTexture0` content is correct.
- If the normal direction makes the refraction offset inverted or abnormal, check `TransparentNormalEncoded` and the transparent normal output space.
- If performance is insufficient, prefer reducing transparent object coverage, disabling transparent SSR, or shortening `MaxRayDistance`. Do not break opaque / transparent data dependencies.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general reasoning for G-buffer preparation, full-screen algorithms, merge, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modification, binding, material modification scope, missing material macro migration, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: opaque SSR pass chain, binding path recalculation, and validation style.
- `Refraction_Reference/PhysicallyBased_glass.frag.glsl`: output conventions for glass material normal, SSRMask, and refraction params.
- `Refraction_Reference/SSR Refract.frag.glsl`: main screen-space refraction algorithm inputs and parameters.
- `Refraction_Reference/FresnelSSR.frag.glsl`: transparent Fresnel SSR inputs and parameters.
- `Refraction_Reference/RefractionMerge.frag.glsl`: final composition logic for refraction, reflection, and transparent surface.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.DepthTextureFormat` generates a bindable `ResultDepthTexture`.
- `PixelFormat1/2/3` enable additional MRT color targets. Their results can only be source values for subsequent blit/material input binding expressions and are referenced through `ResultTexture1/2/3`.
- Transparent refraction depends on separate opaque and transparent producers. The same pass cannot both generate and consume a result that has not been generated yet.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
