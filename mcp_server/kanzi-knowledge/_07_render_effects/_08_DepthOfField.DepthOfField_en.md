# Depth Of Field (DOF) Recipe

## Purpose

Add depth of field to a Kanzi project. This recipe is intended for scenes where the focus depth range should stay sharp while foreground and background areas blur based on defocus, helping emphasize the focused subject. Tilt-shift, focus transitions, and bokeh can also be extended from the same data chain.

DOF is a concrete example of the `Depth-only Producer + Multi-pass Filter Chain + Merge` pattern from `../00_effects_cookbook_base.md`: first generate camera-direction linear depth, then draw sharp scene color. The DOF CoC pass computes foreground/background defocus from the focus world position, camera matrix, and linear depth, and outputs two blur results. The DOF Composite pass then composites the sharp scene, far blur, and near blur into the final output chain.

The DOF data flow is:

```text
Focus anchor node + scene camera
  -> Draw Linear Depth: render camera-space linear depth
  -> Draw Scene: render sharp scene color
  -> DOF CoC pass: compute focus depth, far blur and near blur
  -> DOF Composite pass: composite sharp scene + far blur + near blur
  -> Final output / blit
```

## Required Inputs

- Scene color: `Draw Scene` pass `CompositionTargetRenderPass.ResultTexture0`.
- Linear depth: `Draw Linear Depth` pass `CompositionTargetRenderPass.ResultTexture0`.
- Scene camera matrix: a `DrawObjectsRenderPass.CameraMatrix` from the same camera chain that renders `Draw Scene`.
- Scene camera near/far plane: `DrawObjectsRenderPass.NearFarPlane` from the same camera chain.
- Focus world position: a `vec3` from a focus anchor node or user-provided focus object.
- DOF CoC / blur material: `DOF_CoC_BlurMaterial`.
- DOF composite material: `DOF_CompositeMaterial`.

## Reference Assets

Reference folder: `DepthOfField_Reference`

- `LinearDepthMaterial.kzexport`: linear depth material import asset.
- `LinearDepth.frag.glsl` / `LinearDepth.vert.glsl`: shader reference for camera-space linear depth producer.
- `DOF_CoC_BlurMaterial.kzexport`: CoC and blur material import asset.
- `DOF_CoC_Blur.frag.glsl` / `DOF_CoC_Blur.vert.glsl`: shader reference for far/near blur outputs.
- `DOF_CompositeMaterial.kzexport`: final DOF composite material import asset.
- `DOF_Composite.frag.glsl` / `DOF_Composite.vert.glsl`: shader reference for final composition.

The reference linear depth shader writes:

| Output | Meaning |
| --- | --- |
| `outColor.r` | linear depth in `[0, 1]`, computed from `kzCameraMatrix` and `kzCameraNearFarPlane` |
| `outColor.a` | `1.0` |

The reference CoC / blur shader uses:

| DOF CoC material input / uniform | Meaning |
| --- | --- |
| `Texture0` | Sharp scene color from `Draw Scene.ResultTexture0` |
| `Texture1` | Linear depth from `Draw Linear Depth.ResultTexture0` |
| `SceneCameraMatrix` | Camera matrix from the scene draw objects pass |
| `SceneCameraNearFarPlane` | Near/far plane from the scene draw objects pass |
| `FocusWorldPosition` | World-space focus point |
| `FocusRange01` | Clear focus range in normalized linear depth |
| `BlurScale` | Global blur scale |
| `MaxBlurRadiusPixels` | Maximum blur radius in pixels |
| `NearBlurScale` | Near / foreground blur scale |
| `FarBlurScale` | Far / background blur scale |

The reference CoC / blur shader outputs:

| Output | Result texture | Meaning |
| --- | --- | --- |
| `outFarBlur` | `DOF CoC.ResultTexture0` | Far/background blur color; alpha stores far blur weight |
| `outNearBlur` | `DOF CoC.ResultTexture1` | Near/foreground blur color; alpha stores near blur weight |

The reference composite shader uses:

| Composite material input | Binding source semantics |
| --- | --- |
| `Texture0` | Sharp scene color from `Draw Scene.ResultTexture0` |
| `Texture1` | Far blur from `DOF CoC.ResultTexture0` |
| `Texture2` | Near blur from `DOF CoC.ResultTexture1` |

Composite logic first mixes sharp scene with far blur by `farBlur.a`, then mixes that result with near blur by `nearBlur.a`.

## Agent Decision Policy

### Automatic Determination

The agent should first check whether the project already has a main scene pass, final output pass, opaque object source, scene draw objects usable for the depth pass, and a user-specified or uniquely identifiable focus anchor node. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prefer reusing existing scene passes, final blits, depth passes, and focus objects in the project. Import `LinearDepthMaterial.kzexport`, `DOF_CoC_BlurMaterial.kzexport`, and `DOF_CompositeMaterial.kzexport` only when linear depth, CoC/blur, or composite materials are missing.

### Default Strategy

- By default, create an independent `Draw Linear Depth` pass that outputs `R32_SFLOAT` camera-space linear depth.
- By default, let `Draw Linear Depth` draw the same opaque scene objects as the main scene pass. Do not draw UI, debug anchors, or purely transparent objects.
- By default, create a `DOF Group` containing two `CompositionTargetRenderPass` nodes: `DOF CoC` and `DOF Composite`.
- By default, `DOF CoC` outputs two color targets: far blur and near blur.
- By default, `DOF Composite` outputs the final DOF color and is sampled by the subsequent final blit/output.
- If the user has not specified a focus locator node, by default create a non-rendering Sphere node under `Scene` in the Node Tree named `DOF Focus Position Anchor`, and add a recognizable alias such as `DOFAnchor`.
- By default, pass the focus world coordinate from the anchor's `Node3D.RenderTransformation` to `FocusWorldPosition`.

### Cases Requiring User Confirmation

Ask the user only in the following cases where the agent cannot determine the correct choice reliably:

- The main scene pass or final output pass cannot be uniquely identified.
- The project has multiple camera / viewport / render pass chains, and it is unclear which one DOF should apply to.
- Multiple objects could be focus targets, and the user has not specified the focus object.
- The project already has depth of field, a post-processing stack, or custom final composite, and the insertion point has an obvious trade-off.
- Focus must follow runtime logic, animation, or user interaction, but the current project has no usable focus node / property.

Do not ask the user only because blur radius, focus range, or near/far blur scale are adjustable. First build a verifiable chain with default values, then mention parameter tuning.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the main scene render pass. It is usually a `CompositionTargetRenderPass` that outputs scene color and contains `Clear`, `Gather Lights`, and `Draw Objects`.
2. Find a `DrawObjectsRenderPass` that uses the scene default camera and can provide `CameraMatrix` and `NearFarPlane`. It can be `Draw Scene/Gather Lights/Draw Objects` or an equivalent draw objects node in the same camera chain.
3. Find the final blit / output pass that produces the final image. DOF Composite must be placed after `Draw Scene` and before final output.
4. Confirm that the depth pass, scene pass, CoC pass, and composite pass use the same scene camera / viewport chain.

Pass order must be:

```text
Draw Linear Depth
  -> Draw Scene
  -> DOF CoC
  -> DOF Composite
  -> Final Output
```

### 2. Configure Focus Anchor

If the user specifies a focus node, prefer using that node's world position. If no focus node is specified, create a non-rendering Sphere node under `Scene` in the Node Tree:

```text
Scene
|- DOF Focus Position Anchor (Sphere node, alias: DOFAnchor)
```

The focus anchor is used only to provide the focus position and usually should not participate in rendering. If it is a visible mesh, exclude it from the main scene object source or set it debug-only / hidden to prevent it from appearing in the final image.

Pass the anchor's world position to `FocusWorldPosition` on `DOF CoC Blit`. If using a render pass prefab / viewport-level intermediate property, use the following semantics:

| Binding target | Source semantics |
| --- | --- |
| `FocusWorldPosition.x` | `{#DOFAnchor/Node3D.RenderTransformation}.x` |
| `FocusWorldPosition.y` | `{#DOFAnchor/Node3D.RenderTransformation}.y` |
| `FocusWorldPosition.z` | `{#DOFAnchor/Node3D.RenderTransformation}.z` |
| `DOF CoC Blit.FocusWorldPosition` | Viewport / prefab property `FocusWorldPosition` |

If the current project can bind directly from `DOF CoC Blit` or its material input to the focus node, direct binding is also acceptable. The key point is that `FocusWorldPosition` must be a focus position in the same world space as the scene camera.

### 3. Configure Draw Linear Depth

Create a `Draw Linear Depth` `CompositionTargetRenderPass` with the following structure:

```text
Draw Linear Depth (CompositionTargetRenderPass)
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

- `DrawObjectsRenderPass.ObjectSource` uses the main scene opaque object source, or an equivalent set of opaque scene objects in the project.
- `DrawObjectsRenderPass.Material = LinearDepthMaterial`, from `LinearDepthMaterial.kzexport` or an equivalent material.
- Use the same camera as the main scene pass.

Perspective projection depth itself is nonlinear, and extreme near/far planes reduce DOF focus and edge transition precision. During implementation, set the camera near plane as large as the project can accept, and use the reference `LinearDepth` material to output re-linearized depth.

### 4. Configure Draw Scene

`Draw Scene` outputs sharp scene color:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Scene color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` or existing HDR/LDR scene format |

If the main scene pass already exists, prefer reusing its `ResultTexture0`. Do not replace the user's existing scene material just for DOF. DOF only needs scene color and linear depth.

### 5. Configure DOF CoC Pass

Create a `DOF Group`, then create `DOF CoC` inside it:

```text
DOF Group
|- DOF CoC (CompositionTargetRenderPass)
|  |- Clear
|  |- DOF CoC Blit
|- DOF Composite (CompositionTargetRenderPass)
   |- Clear
   |- DOF Composite Blit
```

`DOF CoC` outputs far blur and near blur:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Far blur + far weight | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Near blur + near weight | `CompositionTargetRenderPass.PixelFormat1` | `R16G16B16A16_FLOAT` |

Configure `DOF CoC/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearColor1 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearDepth = 1.0`.

`DOF CoC Blit` uses the material imported from `DOF_CoC_BlurMaterial.kzexport`, or a project material with equivalent uniforms.

Input semantics for `DOF CoC Blit`:

| Blit material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Draw Scene` `CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` | `Draw Linear Depth` `CompositionTargetRenderPass.ResultTexture0` |
| `SceneCameraMatrix` | Scene `DrawObjectsRenderPass.CameraMatrix` |
| `SceneCameraNearFarPlane` | Scene `DrawObjectsRenderPass.NearFarPlane` |
| `FocusWorldPosition` | Focus anchor world position |
| `FocusRange01` | Algorithm material / blit parameter |
| `BlurScale` | Algorithm material / blit parameter |
| `MaxBlurRadiusPixels` | Algorithm material / blit parameter |
| `NearBlurScale` | Algorithm material / blit parameter |
| `FarBlurScale` | Algorithm material / blit parameter |

Binding expression paths must be recalculated from the real RenderPass Tree in the current project. The following shows only source property shapes:

```text
Scene color source shape: {@<relative path from DOF CoC Blit to Draw Scene>/CompositionTargetRenderPass.ResultTexture0}
Linear depth source shape: {@<relative path from DOF CoC Blit to Draw Linear Depth>/CompositionTargetRenderPass.ResultTexture0}
SceneCameraMatrix source shape: {@<relative path from DOF CoC Blit to Scene Draw Objects>/DrawObjectsRenderPass.CameraMatrix}
SceneCameraNearFarPlane source shape: {@<relative path from DOF CoC Blit to Scene Draw Objects>/DrawObjectsRenderPass.NearFarPlane}
```

`SceneCameraMatrix` and `SceneCameraNearFarPlane` only need to bind to any `DrawObjectsRenderPass` in scene rendering that uses the same default scene camera. Do not bind them to temporary material properties in the depth pass, and do not bind them to a different viewport/camera chain.

### 6. Configure DOF Composite Pass

`DOF Composite` outputs the final depth-of-field result:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| DOF composited color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |

Configure `DOF Composite/Clear`:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 1)`.
- `ClearRenderPass.ClearDepth = 1.0`.

`DOF Composite Blit` uses the material imported from `DOF_CompositeMaterial.kzexport`, or a project material with equivalent texture inputs.

Input semantics for `DOF Composite Blit`:

| Composite material input | Binding source semantics |
| --- | --- |
| `Texture0` | `Draw Scene` `CompositionTargetRenderPass.ResultTexture0` |
| `Texture1` | `DOF CoC` `CompositionTargetRenderPass.ResultTexture0` |
| `Texture2` | `DOF CoC` `CompositionTargetRenderPass.ResultTexture1` |

Final output / final blit should sample `DOF Composite` `CompositionTargetRenderPass.ResultTexture0`. Do not sample intermediate blur textures from `DOF CoC` in the final output, and do not output linear depth directly.

## Default Parameters

Prefer using the default values included in the imported assets from `DepthOfField_Reference`. If parameters need to be created or filled manually, use the following conservative initial values:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `FocusWorldPosition` | focus anchor world position | Provided by a user-specified focus node or `DOFAnchor`. |
| `FocusRange01` | `0.02` | Range that remains sharp in normalized linear depth. |
| `BlurScale` | `80.0` | Global blur strength. |
| `MaxBlurRadiusPixels` | `12.0` | Maximum blur radius; values that are too high increase cost and artifacts. |
| `NearBlurScale` | `1.0` | Foreground blur multiplier. |
| `FarBlurScale` | `1.0` | Background blur multiplier. |

In the reference `DOF_CoC_Blur.frag.glsl`, `SampleCount` is the constant `64`, and `PoissonSampleCount` is `16`. To adjust sample counts, modify shader code. After modifying the shader, always run `Sync with Uniforms`.

## Validation Checklist

After completion, check:

- Pass order is `Draw Linear Depth -> Draw Scene -> DOF CoC -> DOF Composite -> Final Output`.
- `Draw Linear Depth` `PixelFormat0` is `R32_SFLOAT` or an equivalent high-precision format.
- `Draw Linear Depth/Clear` `ClearColor0` is `(1, 1, 1, 1)`, and `ClearDepth` is `1.0`.
- `Draw Linear Depth/Draw Objects With Material` uses `LinearDepthMaterial` and draws opaque scene objects in the same camera chain as the main scene.
- `DOF CoC` has `PixelFormat0` and `PixelFormat1` enabled.
- `DOF CoC/Clear` `ClearColor0/1` are both `(0, 0, 0, 0)`.
- `DOF CoC Blit.Texture0` is bound to sharp scene color, and `Texture1` is bound to linear depth.
- `SceneCameraMatrix`, `SceneCameraNearFarPlane`, scene color, and linear depth all come from the same scene / camera / viewport chain.
- `FocusWorldPosition` comes from the user-specified focus node or `DOFAnchor`, and it is in the same world space as the scene camera.
- `DOF CoC.ResultTexture0` represents far blur, `ResultTexture1` represents near blur, and their alpha channels store blur weights.
- `DOF Composite Blit.Texture0/1/2` are bound respectively to sharp scene, far blur, and near blur.
- Final output / final blit samples `DOF Composite.ResultTexture0`, not an incorrect intermediate result from `DOF CoC`.
- Every binding expression has been recalculated from the real target/source hierarchy of the current RenderPass Tree, without copying the number of `../` segments from the recipe.
- If shader code, uniforms, or material type macros of `LinearDepth`, `DOF_CoC_Blur`, or `DOF_Composite` were changed, `Sync with Uniforms` has been run.

## Failure Handling

- If there is no depth of field at all, first check whether final output samples `DOF Composite.ResultTexture0`, and whether `DOF CoC` / `DOF Composite` execute after `Draw Scene`.
- If the whole image is blurred, check whether `FocusWorldPosition` is correct, whether `FocusRange01` is too small, and whether the focus anchor is too close to or too far from the camera.
- If foreground or background blur direction is reversed, check whether `SceneCameraMatrix`, `SceneCameraNearFarPlane`, and linear depth come from the same camera chain.
- If only background blur or only foreground blur is visible, check `NearBlurScale`, `FarBlurScale`, and whether `DOF CoC.ResultTexture0/1` are correctly bound to the composite pass.
- If there is a visible halo near edges, lower `MaxBlurRadiusPixels` or `BlurScale`, and confirm that the depth pass does not draw the focus anchor, UI, or transparent debug objects.
- If the DOF result flickers or changes abnormally with the viewport, check whether `kzViewport`, scene color, linear depth, and CoC pass dimensions match.
- If performance is insufficient, prefer lowering `MaxBlurRadiusPixels` or `BlurScale`. Adjusting `SampleCount` is a shader modification and must be followed by `Sync with Uniforms`.

## Knowledge References

Use materials in the Knowledge folder to confirm the following points when necessary:

- `../00_effects_cookbook_base.md`: general reasoning for depth producers, multi-pass filter chains, merge, and validation.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass modification, binding, material modification scope, and `Sync with Uniforms`.
- `../01_Reflections/ScreenSpaceReflection(SSR).md`: recipe section structure, binding path recalculation, and validation writing style.
- `DepthOfField_Reference/LinearDepth.frag.glsl`: normalized linear depth output logic.
- `DepthOfField_Reference/DOF_CoC_Blur.frag.glsl`: focus depth, near/far CoC, Poisson blur, and two-MRT output semantics.
- `DepthOfField_Reference/DOF_Composite.frag.glsl`: final composition logic for sharp scene, far blur, and near blur.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.PixelFormat0` can be used as a camera linear depth render target and provided to subsequent material bindings through `ResultTexture0`.
- `CompositionTargetRenderPass.PixelFormat0/1` can be used for the two DOF CoC color targets: far and near.
- `ResultTextureN` can only be a source in binding expressions. It cannot be copied as a static texture.
- After changing material type macros or shader code, always run `Sync with Uniforms`.
