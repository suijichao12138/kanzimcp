# Planar Reflection Recipe

## Purpose

Add planar reflection to a Kanzi project. This recipe is suitable for effects where a single plane, such as water, a mirror, a floor, or a screen, needs to reflect the scene.

Planar Reflection is a concrete example of the `render target texture + object material sampling` pattern in `../00_effects_cookbook_base.md`: first render the reflected scene into an FBO with a reflection camera mirrored across the reflection plane, then let the target plane material sample that FBO during the final scene draw.

The data flow of Planar Reflection is:

```text
Scene camera + reflector plane transform
  -> ReflectionCamera transform binding
  -> Draw Reflection pass: render reflected scene into ResultTexture0
  -> Main Scene Draw Objects pass: expose PlanarReflectionMap and PlanarReflectionViewProjection
  -> Reflective plane material: sample PlanarReflectionMap by projected UV
```

One planar reflection pass corresponds to one reflection camera and one reflector plane. Multiple reflector planes require multiple reflection cameras, multiple reflection passes, and their own bindings. Do not let multiple planes share the same incorrect reflection camera.

## Required Inputs

- Reflector plane node: a Node Tree node that defines the reflection plane space, such as a mirror or water surface `Model3D` / `Node3D`.
- Main scene camera: the camera used for normal scene rendering.
- Reflection camera: a camera mirrored from the main camera across the reflector plane, usually with the alias `ReflectionCamera`.
- Reflection render target: `CompositionTargetRenderPass.ResultTexture0` of `Draw Reflection`.
- Reflection draw pass matrices: `DrawObjectsRenderPass.ProjectionMatrix` and `DrawObjectsRenderPass.CameraMatrix` inside the reflection pass.
- Reflective plane material: `PhysicallyBased_mirror` or an equivalent `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION` material.

## Reference Assets

Reference folder: `02_Planar_Reference`

- `PhysicallyBased_mirror.kzexport`: PBR mirror material import asset with planar reflection support.
- `PhysicallyBased_mirror.frag.glsl` / `PhysicallyBased_mirror.vert.glsl`: shader reference for porting planar reflection support to another material.

The reference mirror material uses:

| Material macro / uniform | Meaning |
| --- | --- |
| `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION` | Enables planar reflection sampling in the material |
| `PlanarReflectionMap` | Reflection texture sampled by projected UV |
| `PlanarReflectionViewProjection` | Reflection camera view-projection matrix used to project world position |

Reference shader behavior:

- Vertex shader calculates `vPlanarReflectionPosition = PlanarReflectionViewProjection * positionWorld`.
- Fragment shader converts `vPlanarReflectionPosition` to projected UV by `PositionToProjectedUVs(vPlanarReflectionPosition, 0.0).xy`.
- Fragment shader samples `PlanarReflectionMap` with `textureLod`; roughness can choose mip level when mipmaps are available.

## Agent Decision Policy

### Automatic Decision

The agent should first check whether the project already has a clear reflector plane node, main scene camera, main scene draw pass, and reflection pass that can execute before the scene pass. If these objects can be uniquely identified, modify the project directly according to this recipe without asking the user.

The agent should prioritize reusing the project's existing mirror/PBR material. Use `PhysicallyBased_mirror.kzexport` as an import reference, or refer to `PhysicallyBased_mirror.frag.glsl` / `PhysicallyBased_mirror.vert.glsl` to migrate only the minimum necessary code, only when `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION`, `PlanarReflectionMap`, or `PlanarReflectionViewProjection` logic is missing.

### Default Strategy

- By default, create one independent `ReflectionCamera` for each reflector plane and set its alias to `ReflectionCamera` or to a unique alias with plane semantics, such as `MirrorReflectionCamera`.
- By default, create or reuse a `Draw Reflection` `CompositionTargetRenderPass` and execute it before the main `Scene` pass.
- By default, set `CompositionTargetRenderPass.PixelFormat0 = R16G16B16A16_FLOAT` on `Draw Reflection`; if the project already has an HDR scene color format, reuse the project format.
- By default, point `DrawObjectsRenderPass.Camera` inside `Draw Reflection` to `#ReflectionCamera`.
- By default, use `PhysicallyBased_mirror.kzexport` as the mirror material import reference; if the target plane already has a project-specific material, migrate only the planar reflection receiving logic.

### Cases Requiring User Confirmation

Ask the user only in the following cases where reliable automatic decisions are not possible:

- It is not possible to uniquely determine which Node Tree node is the reflector plane.
- It is not possible to uniquely determine which camera is the main scene camera.
- Multiple render passes could be the main scene pass, and the execution order and final output path cannot be determined.
- Multiple reflector planes are needed, but the user did not specify which planes need independent reflections.
- A major rewrite of a user custom material is required, rather than importing `PhysicallyBased_mirror.kzexport` or migrating the minimum planar reflection receiving logic.

Do not ask the user merely because the reflection texture format, clear color, or material roughness default is adjustable. Set parameters according to the default strategy first, then mention the adjustable range after completion.

## Implementation Steps

### 1. Inspect Existing Scene

1. Find the target reflector plane node. When the user says "plane", "mirror", "water surface", "floor", and similar terms, this means the actual object node in the Node Tree by default, not a pass node in the RenderPass Tree.
2. Find the main scene camera and confirm that it is responsible for the final scene draw.
3. Find the main scene render pass. Usually it is a `CompositionTargetRenderPass` that contains `Clear`, `Gather Lights`, and `Draw Objects`.
4. Confirm or create the `Draw Reflection` pass and place it before the main scene pass. The mirror material in the main scene pass depends on `Draw Reflection/CompositionTargetRenderPass.ResultTexture0` and must not sample that texture before it has been generated.
5. Check the `ObjectSource` of the reflection pass. Usually it should draw the scene objects that need to appear in the reflection; if the mirror plane itself would cause feedback, occlusion, or duplicate drawing, exclude that plane from the reflection pass object set.

### 2. Configure Reflective Plane Material

Modify only the `Model3D.Material` actually applied to the target reflector plane node. Do not modify same-named, similar, or reference materials that are not used by the target plane.

Prefer the project's existing mirror/PBR material and set the following macro or equivalent functionality:

- `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION = 1`

After modifying material type macros or shader code, you must immediately run `Sync with Uniforms` for that material type.

If the existing target plane material lacks planar reflection receiving logic, prefer using `PhysicallyBased_mirror.kzexport` as an importable reference material. Only when the user requires keeping the existing custom material, or when migration into the existing material is necessary, refer to `PhysicallyBased_mirror.frag.glsl` and `PhysicallyBased_mirror.vert.glsl` to add the minimum required logic.

Material uniform bindings should point to the actual receiving properties exposed by the render pass:

| Material uniform | Binding source |
| --- | --- |
| `PlanarReflectionMap` | `{##RenderPass/PlanarReflectionMap}` |
| `PlanarReflectionViewProjection` | `{##RenderPass/PlanarReflectionViewProjection}` |

Agent output note:

```text
The sharpness of planar reflection is mainly affected by the Draw Reflection output resolution, material roughness, and mipmaps. Higher roughness makes the reflection blurrier.
```

### 3. Configure Reflection Camera

Create or reuse a reflection camera in the Node Tree. This camera should use the main camera transform mirrored relative to the reflector plane, and it should have an alias so that `DrawObjectsRenderPass.Camera` in the render pass can reference it.

Recommended alias:

```text
ReflectionCamera
```

If the project already has multiple planar reflections, use a unique alias, such as:

```text
MirrorAReflectionCamera
WaterReflectionCamera
```

The `Render Transformation` binding expression of the reflection camera must be recalculated according to the actual paths in the current Node Tree. The expression below only shows the source property shape. Do not directly copy the number of `../` segments or node names.

```text
plane = MATRIX4X4({@<relative path from ReflectionCamera to reflector plane>/Node3D.FinalTransformation})
cam = MATRIX4X4({@<relative path from ReflectionCamera to main camera>/Node3D.FinalTransformation})
flip = Matrix4(-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
flipz = Matrix4(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1)
camLocal = INVERSE(plane) * cam
reflect = plane * flipz
ExtractSRT3D(reflect * camLocal * flip)
```

You must first confirm:

1. Which `ReflectionCamera` has the binding target `Render Transformation`.
2. The real Node Tree path of the reflector plane node.
3. The real Node Tree path of the main camera.
4. The plane's local coordinate axes are consistent with the mirror transform convention above; if the reference plane has a different orientation, adjust the flip axis instead of copying the expression as-is.

### 4. Configure Reflection Pass

Create or reuse a `Draw Reflection` pass with the following structure:

```text
Draw Reflection (CompositionTargetRenderPass)
|- Clear
|- Gather Lights
   |- Draw Objects
Scene (CompositionTargetRenderPass)
|- ...
```

`Draw Reflection` must be located before the main `Scene` pass. It outputs the reflection map sampled by the mirror material in the main scene pass.

`Draw Reflection` output:

| Data | Kanzi property | Default format |
| --- | --- | --- |
| Reflection color | `CompositionTargetRenderPass.PixelFormat0` | `R16G16B16A16_FLOAT` |
| Depth | depth buffer or `DepthTextureFormat` only if later sampling is needed | project default |

Configure the `Clear` child node of this pass:

- `ClearRenderPass.ClearColor0 = (0, 0, 0, 0)`.
- `ClearRenderPass.ClearDepth = 1.0`.

Configure `Draw Reflection/Gather Lights/Draw Objects`:

- `DrawObjectsRenderPass.Camera = #ReflectionCamera`, or use the unique reflection camera alias created for the current plane.
- `DrawObjectsRenderPass.ObjectSource` covers the objects that need to appear in the reflection.
- If the reflector plane itself should not be drawn by the reflection pass, make sure `ObjectSource` / tag filters exclude it.

Do not use the reflection camera on `DrawObjectsRenderPass.Camera` of the main scene pass. The reflection camera is only for the `Draw Reflection` pass.

### 5. Expose Reflection Result To Scene Draw

Find the `DrawObjectsRenderPass` in the main `Scene` pass that draws the target reflector plane, and provide the properties required by the material uniforms on that pass or on an explicit render pass receiving node:

- `PlanarReflectionMap`
- `PlanarReflectionViewProjection`

The binding source of `PlanarReflectionMap` is `CompositionTargetRenderPass.ResultTexture0` of `Draw Reflection`. The path must be recalculated from the node where the receiving property is located.

Path shape example:

```text
PlanarReflectionMap source shape: {@<relative path from receiving Scene Draw Objects / render pass property to Draw Reflection>/CompositionTargetRenderPass.ResultTexture0}
```

`PlanarReflectionViewProjection` should come from the `DrawObjectsRenderPass` that actually draws the reflected scene in the reflection pass, not from the main scene camera.

Binding expression shape:

```text
proj = {@<relative path from receiving Scene Draw Objects / render pass property to Draw Reflection Draw Objects>/DrawObjectsRenderPass.ProjectionMatrix}

view = {@<relative path from receiving Scene Draw Objects / render pass property to Draw Reflection Draw Objects>/DrawObjectsRenderPass.CameraMatrix}

proj * view
```

In different projects, `Draw Reflection`, `Scene`, and `Draw Objects` may be located at different relative levels. You must use the real paths. Do not copy any fixed number of `../` segments from this recipe or from a reference.

The `PlanarReflectionMap` and `PlanarReflectionViewProjection` uniform bindings on the object material should point to `##RenderPass/...` or to an explicit render pass source. Do not set `CompositionTargetRenderPass.ResultTexture0` directly on an object node or material default value.

## Default Parameters

Prefer the default values that come with the imported assets in `02_Planar_Reference`. If manual creation or parameter completion is needed, use the conservative initial values below:

| Parameter | Initial value | Notes |
| --- | --- | --- |
| `ReflectionCamera` alias | `ReflectionCamera` | Must be changed to a unique alias when multiple planar reflections exist. |
| `Draw Reflection.PixelFormat0` | `R16G16B16A16_FLOAT` | Reflection color output; prefer reusing the project's HDR scene color format. |
| `ClearColor0` | `(0, 0, 0, 0)` | Reflection pass color clear. |
| `ClearDepth` | `1.0` | Standard depth clear. |
| Material roughness | material default | Higher roughness makes the reflection blurrier; the reference shader can use mip level to simulate rough reflection. |

If the project has a tight performance budget, first reduce the reflection render target resolution or reduce the `ObjectSource` coverage of the reflection pass, rather than breaking the camera/pass/binding data flow.

## Validation Checklist

Check after completion:

- The `Draw Reflection` pass executes before the main `Scene` pass.
- Each reflector plane has its own reflection camera; multiple planes do not incorrectly share the same camera.
- The `Render Transformation` binding of `ReflectionCamera` uses the real plane and main camera paths of the current project and does not copy example paths.
- `Draw Reflection` has `PixelFormat0` enabled and `ClearColor0` set.
- `ClearDepth` is `1.0`.
- `Draw Reflection/Gather Lights/Draw Objects` uses the reflection camera, not the main camera.
- `Draw Reflection.ObjectSource` covers the objects that need to appear in the reflection and excludes the reflector plane itself when needed.
- `PlanarReflectionMap` references `Draw Reflection/CompositionTargetRenderPass.ResultTexture0` through a binding expression.
- `PlanarReflectionViewProjection` comes from the projection and camera matrix of the reflection pass, not from the main scene pass.
- Every binding expression has been recalculated according to the real target/source levels in the current Node Tree / RenderPass Tree and does not copy the number of `../` segments from this recipe.
- The target plane material actually enables `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION` or equivalent logic.
- Any material with modified shader, uniform, or material type macros has had `Sync with Uniforms` executed.
- Only the material actually applied to the target reflector plane node is modified; unused same-named or similar materials are not modified.
- The `PlanarReflectionMap` and `PlanarReflectionViewProjection` uniform bindings on the object material point to `##RenderPass` or to an explicit render pass source.

## Failure Handling

- If there is no reflection effect, first check whether `Draw Reflection` executes before the main `Scene`, whether `PlanarReflectionMap` is bound to `ResultTexture0`, and whether the target material enables `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION`.
- If the reflection is misplaced or drifts with the camera, first check the `ReflectionCamera` transform binding, reflector plane path, main camera path, and whether `PlanarReflectionViewProjection` comes from the reflection pass.
- If the reflection is flipped vertically or horizontally, check the reflector plane local coordinate axes and the `flip` / `flipz` choice; do not try to hide a camera transform error by only adjusting UVs.
- If the reflection image is empty or completely black, check the reflection pass `ObjectSource`, camera alias, clear/depth, pass order, and target format.
- If only some objects appear in the reflection, check whether the reflection pass tag filter / `ObjectSource` covers those objects.
- If the mirror itself appears in the reflection and causes feedback or duplication, exclude the reflector plane object from the reflection pass.

## Knowledge References

When needed, use the materials in the Knowledge folder to confirm the following points:

- `../00_effects_cookbook_base.md`: common data flow for render target texture, object material sampling, bindings, and parameter locations.
- `../RenderPass_Modifying_Constraints.md`: hard constraints for RenderPass, bindings, material modification scope, and `Sync with Uniforms`.
- `ScreenSpaceReflection(SSR).md`: section structure and material/pass/binding validation approach for reflection recipes.
- `02_Planar_Reference/PhysicallyBased_mirror.kzexport`: PBR mirror material import asset with planar reflection support.
- `02_Planar_Reference/PhysicallyBased_mirror.vert.glsl`: vertex logic for `KANZI_SHADER_RECEIVE_PLANAR_REFLECTION`, `PlanarReflectionViewProjection`, and `vPlanarReflectionPosition`.
- `02_Planar_Reference/PhysicallyBased_mirror.frag.glsl`: fragment logic for `PlanarReflectionMap`, projected UV, and planar reflection lighting.

Confirmed Kanzi / recipe mechanisms:

- `CompositionTargetRenderPass.PixelFormat0` generates a bindable `ResultTexture0`.
- `ResultTexture0` can only be used as a binding expression source and cannot be set directly on an object node or material default value.
- When an object material consumes render pass properties, material type bindings should point to `##RenderPass` or to an explicit render pass source.
- After modifying material type macros or shader code, `Sync with Uniforms` must be executed.
