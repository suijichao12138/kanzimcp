# Emissive Bloom Recipe

## Purpose

Add emissive bloom to a Kanzi project. This recipe is intended for projects that need bright or emissive objects to create a glow spread, then composite the bloom result back into the final image.

Emissive Bloom is a concrete example of the `G-buffer preparation + full-screen algorithm + multi-pass filter chain + merge` pattern from `../00_effects_cookbook_base.md`: the scene pass outputs HDR scene color, the threshold pass extracts bright regions, multiple Gaussian bloom passes spread the result at several scales, the bloom merge pass combines the multi-scale outputs, and the final merge pass composites scene color with bloom color.

The Emissive Bloom data flow is:

```text
Emissive / HDR objects material
  -> Scene composition target pass: HDR scene color
  -> Bloom Threshold blit: extract bright mask
  -> Bloom Pass 1..4: multi-scale Gaussian blur chain
  -> Bloom Output blit: merge blur levels
  -> Final Merge blit: composite scene color + bloom result
```

Bloom depends on a source color that is bright enough. Emissive materials, HDR textures, or bright highlight colors are usually prerequisites for stable bloom. If the source color does not exceed the threshold, the bloom pass itself cannot generate a glow from nothing.

## Required Inputs

- Scene color: the main `CompositionTargetRenderPass.ResultTexture0`; an HDR color format is recommended.
- Bright source: emissive material, HDR texture, strong highlight region, or another color that exceeds the bloom threshold.
- Bloom threshold material: extracts bright regions from scene color.
- Bloom filter chain: multiple Gaussian bloom passes that generate multi-scale blur using different radius/resolution values.
- Bloom merge material: combines the outputs of multiple bloom passes.
- Final merge material: composites the original scene color and bloom output.

## Reference Assets

Reference folder: `Emmisive_Bloom_Reference`

- `PhysicallyBased.kzexport`: PBR material import asset with emissive texture support.
- `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`: shader reference for emissive input in object material.
- `BloomThreshold.kzexport`: threshold blit material import asset.
- `BloomThreshold.frag.glsl` / `BloomThreshold.vert.glsl`: threshold shader reference.
- `Bloom Pass.kzexport`: reusable bloom filter render pass prefab.
- `GaussianBloom7.kzexport` / `GaussianBloom9.kzexport` / `GaussianBloom13.kzexport` / `GaussianBloom15.kzexport`: Gaussian bloom material assets.
- `GaussianBloom7.frag.glsl` / `GaussianBloom9.frag.glsl` / `GaussianBloom13.frag.glsl` / `GaussianBloom15.frag.glsl`: Gaussian bloom shader references.
- `BloomMerge.frag.glsl` / `BloomMerge.vert.glsl`: multi-level bloom merge shader reference.
- `BloomFinalMerge.kzexport`: final scene + bloom merge material import asset.
- `BloomFinalMerge.frag.glsl` / `BloomFinalMerge.vert.glsl`: final merge shader reference.

The reference bloom materials use:

| Material / pass | Inputs | Key parameters |
| --- | --- | --- |
| `BloomThreshold` | `Texture0` = scene color | `Threshold` |
| `GaussianBloom*` | `Texture0` = previous bloom texture | `BlurDirection`, `BlurRadius`, `Intensity` |
| `BloomMerge` | `Texture0..3` = bloom pass outputs | `Pass1Multiplier..Pass4Multiplier` |
| `BloomFinalMerge` | `Texture0` = scene color, `Texture1` = bloom output | `BloomIntensity` |

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a main scene `CompositionTargetRenderPass`, a final output/merge pass, target emissive materials, and Bloom reference assets. If the scene color producer, bloom pass chain insertion point, and final output node can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing PBR materials, scene passes, and final color grading / blit materials in the project. Use `PhysicallyBased.kzexport`, `BloomFinalMerge.kzexport`, or port the minimum necessary code from the reference shaders only when emissive or bloom merge logic is missing.

### Default Strategy

- By default, make the main scene pass output HDR scene color, for example `CompositionTargetRenderPass.PixelFormat0 = R16G16B16A16_FLOAT`, or keep the project's existing HDR color format.
- By default, import or reuse `Bloom Pass.kzexport` as a reusable Gaussian bloom pass prefab.
- By default, import or reuse `BloomThreshold.kzexport` as the threshold blit material.
- By default, use 4 bloom passes with progressively lower resolution and larger blur radius to form a multi-scale glow.
- By default, use `BloomFinalMerge.kzexport` as the final scene + bloom compositing material. If the project already has a final color grading pass, port the required `Texture1` bloom input and `BloomIntensity` logic into it.
- By default, only remind the user to configure an emissive source. Unless the user explicitly asks or the target material can be uniquely identified, do not proactively modify emissive parameters on unrelated objects.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The main scene color producer pass cannot be uniquely identified.
- The final output or final color grading blit/pass cannot be uniquely identified.
- The project has multiple candidate materials, and it is unclear which objects should enable emissive.
- The user wants bloom to apply only to specified objects, but the project has no usable mask, tag, or separate emissive buffer.
- The task requires substantial rewriting of a user custom shader instead of importing a reference asset or porting the minimum emissive/bloom merge logic.

Do not ask the user only because `Threshold`, `BloomIntensity`, blur radius, or pass multipliers have adjustable default values. Set the parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass. It is usually a `CompositionTargetRenderPass` containing `Clear`, `Gather Lights`, and `Draw Objects`.
2. Confirm that the scene pass output `CompositionTargetRenderPass.ResultTexture0` is the scene color source for bloom threshold.
3. Find the blit or color grading pass that produces the final image. Bloom final merge must be placed after the bloom chain and become part of the final output chain.
4. Confirm whether objects that should produce bloom already have emissive sources. If there is no emissive or HDR bright source, first inform the user that a source must be configured; do not arbitrarily change unspecified object materials just for bloom.
5. The bloom pass chain must be placed after the scene pass and before the final merge/output pass.

### 2. Configure Emissive Source Materials

The bloom source usually comes from emissive or HDR bright colors. Prefer using existing PBR materials in the project and set the following macro or equivalent functionality:

- `KANZI_SHADER_USE_EMISSIVE_TEXTURE = 1` if using emissive texture.

Modify the `Model3D.Material` actually applied to the target object node only if the user explicitly asks the agent to configure emissive and the target object material can be uniquely identified. Do not modify unused materials with the same, similar, or reference names.

After changing material type macros or shader code, immediately run `Sync with Uniforms` for that material type.

Refer to the emissive logic in `PhysicallyBased.kzexport` or `PhysicallyBased.frag.glsl` / `PhysicallyBased.vert.glsl`:

- `EmissiveTexture` provides the emissive texture.
- `EmissiveFactor` controls emissive color/intensity.
- Scene color must preserve bright or HDR results so the threshold pass can extract them.

Agent output note:

```text
Bloom only amplifies bright regions that exceed Threshold. If no bloom is visible, first confirm that the target material's EmissiveTexture / EmissiveFactor or HDR color is bright enough.
```

### 3. Configure Scene Preparation Pass

The main scene `CompositionTargetRenderPass` should output scene color usable by bloom:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Scene color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` or existing HDR format |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)` if missing.
- `ClearRenderPass.ClearDepth = 1.0` if this pass draws 3D scene objects.

If the current scene pass already outputs HDR scene color correctly, do not create a duplicate scene pass just for bloom. Create or adjust the producer only when the existing scene color cannot be bound, is not the current final image source, or executes later than the bloom pass.

### 4. Configure Bloom Pass Chain

Create a `Bloom` group with the following structure:

```text
Bloom (Group / render pipeline)
|- Scene (CompositionTargetRenderPass)
|- Bloom Group (Group)
|  |- Bloom Threshold (CompositionTargetRenderPass)
|  |  |- Clear
|  |  |- Blit Bloom Threshold
|  |- Bloom Pass 1 (Render Pass View, uses Bloom Pass)
|  |- Bloom Pass 2 (Render Pass View, uses Bloom Pass)
|  |- Bloom Pass 3 (Render Pass View, uses Bloom Pass)
|  |- Bloom Pass 4 (Render Pass View, uses Bloom Pass)
|  |- Bloom Output (CompositionTargetRenderPass)
|     |- Clear
|     |- Blit Bloom Merge
|- Final Merge (CompositionTargetRenderPass or final blit)
```

`Bloom Threshold` outputs the bright mask / bright color. `Bloom Pass 1..4` is the multi-level blur/filter chain. `Bloom Output` combines all bloom levels. `Final Merge` composites scene color with bloom output into the final image.

#### Bloom Threshold

`Bloom Threshold` outputs:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Bright mask / threshold output | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

Configure `Bloom Threshold/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.

Configure `Blit Bloom Threshold`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Threshold` | Default `0.8` |

Texture source paths must be recalculated from the receiving property on `Blit Bloom Threshold`:

```text
Scene color source shape: {@<relative path from Blit Bloom Threshold target to Scene>/CompositionTargetRenderPass.ResultTexture0}
```

#### Bloom Pass 1..4

Import or reuse `Bloom Pass.kzexport` under `Render Pass Prefabs`. `Bloom Pass 1..4` all use Render Pass View:

```text
Bloom Pass N (Render Pass View)
RenderPassView.RenderPassPrefab = Bloom Pass
```

Each Bloom Pass `inputTexture` must be bound to the output of the upstream pass. Do not skip levels or sample the final output.

| Pass | `inputTexture` source | `BloomDirectionV` | `BloomIntensity` | `BloomMaterial` | `BloomRadius` | `ResolutionDivisor` |
| --- | --- | --- | --- | --- | --- | --- |
| `Bloom Pass 1` | `Bloom Threshold/CompositionTargetRenderPass.ResultTexture0` | `(0, 0.5)` | `1.0` | `GaussianBloom7Material` | `2` | `2` |
| `Bloom Pass 2` | `Bloom Pass 1/CompositionTargetRenderPass.ResultTexture0` | `(0, 0.25)` | `1.0` | `GaussianBloom9Material` | `4` | `8` |
| `Bloom Pass 3` | `Bloom Pass 2/CompositionTargetRenderPass.ResultTexture0` | `(0, 0.5)` | `1.5` | `GaussianBloom13Material` | `4` | `16` |
| `Bloom Pass 4` | `Bloom Pass 3/CompositionTargetRenderPass.ResultTexture0` | `(0, 0.5)` | `1.0` | `GaussianBloom15Material` | `4` | `32` |

The relative paths in the table above must be recalculated from the current RenderPass Tree. For example:

```text
Bloom Pass 2 input shape: {@<relative path from Bloom Pass 2 inputTexture to Bloom Pass 1>/CompositionTargetRenderPass.ResultTexture0}
```

If the Bloom Pass property names exposed by the tool/API are different, bind the actual exposed input texture, direction, intensity, material, radius, and resolution divisor properties. Do not create invalid properties with the same names.

#### Bloom Output

`Bloom Output` combines the outputs of four bloom passes:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Merged bloom | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

Configure `Bloom Output/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.

Configure `Blit Bloom Merge`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Bloom Pass 1/CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` | `Bloom Pass 2/CompositionTargetRenderPass.ResultTexture0` |
| `Texture2` | `Bloom Pass 3/CompositionTargetRenderPass.ResultTexture0` |
| `Texture3` | `Bloom Pass 4/CompositionTargetRenderPass.ResultTexture0` |
| `Pass1Multiplier` | `2.0` |
| `Pass2Multiplier` | `1.0` |
| `Pass3Multiplier` | `0.5` |
| `Pass4Multiplier` | `1.0` |

`BloomMerge.frag.glsl` adds `Texture0..3` using the multipliers as weights. Do not write all multipliers into the same property name. Set `Pass1Multiplier`, `Pass2Multiplier`, `Pass3Multiplier`, and `Pass4Multiplier` separately.

### 5. Configure Final Merge Pass

Find the blit or color grading pass that produces the final image. Prefer identifying it by node name, render pass order, and final output chain. If it still cannot be uniquely identified, ask the user which node is responsible for final output.

Prefer reusing the project's existing final blit material. If it has no bloom final merge logic, import `BloomFinalMerge.kzexport` or refer to `BloomFinalMerge.frag.glsl` to port the compositing logic.

The final merge material must sample:

| Final merge material input | Binding source semantics |
| --- | --- |
| `Texture0` input slot / uniform | Scene `CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` input slot / uniform | `Bloom Output/CompositionTargetRenderPass.ResultTexture0` |
| `BloomIntensity` | Default `1.0` |

`BloomFinalMerge.frag.glsl` adds bloom color to scene color and uses `BloomIntensity` to control final bloom strength. Final merge must sample the final merged bloom from `Bloom Output`, not incorrectly sample `Bloom Threshold` or an individual intermediate blur pass.

## Default Parameters

Prefer using the default values included in the imported assets from `Emmisive_Bloom_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `Threshold` | `0.8` | Lower values produce bloom more easily; higher values keep only brighter regions. |
| `BloomIntensity` in final merge | `1.0` | Final bloom compositing strength. |
| `Pass1Multiplier` | `2.0` | Near-scale bloom weight. |
| `Pass2Multiplier` | `1.0` | Mid-scale bloom weight. |
| `Pass3Multiplier` | `0.5` | Large-scale bloom weight. |
| `Pass4Multiplier` | `1.0` | Largest-scale bloom weight. |
| `Scene PixelFormat0` | `R16G16B16A16_FLOAT` | Recommended HDR scene color. |

If the project has a tight performance budget, prefer reducing the number of bloom passes, increasing `ResolutionDivisor`, lowering the Gaussian kernel size, or lowering scene/bloom target resolution instead of breaking the scene -> threshold -> filter chain -> merge data chain.

## Validation Checklist

After completion, check:

- The Scene pass executes before Bloom Threshold, and Bloom Threshold executes before Bloom Pass 1.
- Bloom Pass 1..4 sample the previous pass output in order, without skipping levels or sampling the wrong intermediate result.
- Bloom Output samples the outputs of `Bloom Pass 1..4` and sets `Pass1Multiplier..Pass4Multiplier` separately.
- Final Merge samples Scene `ResultTexture0` and `Bloom Output/ResultTexture0`, not an incorrect threshold or a single blur pass.
- Every `CompositionTargetRenderPass.PixelFormat0` is enabled and has `ClearColor0` set.
- Every pass that draws 3D scene objects has `ClearDepth = 1.0`.
- Every binding expression has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- The texture input slots / uniforms of `Blit Bloom Threshold`, Bloom Pass input, Bloom Output, and Final Merge are all bound to the correct producers.
- If emissive material macros or shaders were changed, `Sync with Uniforms` has been run.
- Only materials actually applied to target object nodes were modified. Unused materials with the same or similar names were not modified.
- Objects that need to produce bloom really have an emissive/HDR source, and its brightness exceeds `Threshold`.

## Failure Handling

- If there is no bloom at all, first check whether the source color exceeds `Threshold`, whether `Bloom Threshold.Texture0` is bound to scene color, and whether Final Merge samples Bloom Output.
- If bloom is fully black, check the `Bloom Threshold` output, Bloom Pass input chain, Bloom Output texture bindings, and pass order.
- If the final image contains only bloom and no original scene, check whether Final Merge `Texture0` is bound to Scene `ResultTexture0`.
- If bloom is too strong or turns into a large blur, first increase `Threshold`, lower `BloomIntensity`, or lower pass multipliers.
- If bloom is too weak, first lower `Threshold`, increase emissive/source brightness, or increase `BloomIntensity`.
- If bloom is correct in the intermediate buffer but has no effect in the final image, check whether Final Merge is in the final output chain and samples `Bloom Output/ResultTexture0`.
- If image performance drops noticeably, reduce pass count, resolution, or blur kernel instead of deleting required bindings.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general data flow for multi-pass filter chains, full-screen blits, merges, and parameter placement.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass, binding, material modification scope, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: section structure and final merge validation style for complex render effect recipes.
- `Emmisive_Bloom_Reference/PhysicallyBased.kzexport`: PBR emissive material import asset.
- `Emmisive_Bloom_Reference/PhysicallyBased.frag.glsl`: material logic for `KANZI_SHADER_USE_EMISSIVE_TEXTURE`, `EmissiveTexture`, and `EmissiveFactor`.
- `Emmisive_Bloom_Reference/BloomThreshold.frag.glsl`: bright extraction logic for `Texture0` and `Threshold`.
- `Emmisive_Bloom_Reference/GaussianBloom*.frag.glsl`: Gaussian blur logic for `Texture0`, `BlurDirection`, `BlurRadius`, and `Intensity`.
- `Emmisive_Bloom_Reference/BloomMerge.frag.glsl`: bloom level merge logic for `Texture0..3` and `Pass1Multiplier..Pass4Multiplier`.
- `Emmisive_Bloom_Reference/BloomFinalMerge.frag.glsl`: final composition logic for scene color and bloom output.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.ResultTexture0` is the color output source for scene, threshold, blur, merge, and related passes.
- Bloom is a filter chain, and final merge should sample the last output of the chain, `Bloom Output/ResultTexture0`.
- `ResultTexture0` can only be a source in binding expressions. It cannot be set directly on object nodes or material default values.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
