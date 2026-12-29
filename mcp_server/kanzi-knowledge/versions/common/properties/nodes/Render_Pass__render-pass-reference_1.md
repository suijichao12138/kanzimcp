---
name: Render_Pass__render-pass-reference_1
version: common
category: properties
description: Kanzi 属性参考（分片 1/2）：Render_Pass__render-pass-reference
---


## Render Pass（`render-pass-reference`）

**特有属性 127 个**；继承属性约 24 个见文末表；独有消息 0 个

### 特有属性

| 属性 | 说明 |
|------|------|
| `Acceleration Structure` |  |
| `Acceleration Structure` |  |
| `Addressing Mode` | Sets how Kanzi handles the texture coordinates of the automatically generated composition target textures outside of the [0, 0] - [1, 1] rectangle: * Repeat sets the texture to repeat outside of these… |
| `Alpha To Coverage Enabled` | Sets whether Alpha To Coverage is enabled or not. |
| `Blue Noise` |  |
| `Calculated Camera Matrix` | The camera matrix that the render pass calculates during rendering from the settings of the Camera and passes to the shader. |
| `Calculated Camera Position` | The camera position that the render pass calculates during rendering from the settings of the Camera and passes to the shader. |
| `Calculated Homogeneous View Position` | The homogeneous view position that the render pass calculates during rendering from the settings of the Camera and passes to the shader. |
| `Calculated Projection Matrix` | The projection matrix that the render pass calculates during rendering from the settings of the Camera and passes to the shader. |
| `Calculated Projection Near And Far Planes` | The distances to the camera near and far planes that the render pass calculates during rendering from the settings of the Camera and passes to the shader. |
| `Clear Color 0` | Sets the color that you want the Clear render pass to use to clear the first (default) color buffer. |
| `Clear Color 1` | Sets the color that you want the Clear render pass to use to clear the second color buffer. |
| `Clear Color 2` | Sets the color that you want the Clear render pass to use to clear the third color buffer. |
| `Clear Color 3` | Sets the color that you want the Clear render pass to use to clear the fourth color buffer. |
| `Clear Depth` | Sets the depth that you want the Clear render pass to use to clear the depth buffer. |
| `Clear Stencil` | Sets the clear stencil that you want the Clear render pass to use to clear the stencil buffer. |
| `Color Mipmap Material 0` | Sets the material to use to generate the mipmaps for the first color result texture (Result Texture 0) of a Composition Target Render Pass. To use the default mipmap generation, remove the property or… |
| `Color Mipmap Material 1` | Sets the material to use to generate the mipmaps for the second color result texture (Result Texture 1) of a Composition Target Render Pass. To use the default mipmap generation, remove the property o… |
| `Color Mipmap Material 2` | Sets the material to use to generate the mipmaps for the third color result texture (Result Texture 2) of a Composition Target Render Pass. To use the default mipmap generation, remove the property or… |
| `Color Mipmap Material 3` | Sets the material to use to generate the mipmaps for the fourth color result texture (Result Texture 3) of a Composition Target Render Pass. To use the default mipmap generation, remove the property o… |
| `Color Write Mode` | Sets which channels the render pass writes to the color buffer. To disable the color write, set the property to None. |
| `Composition Target` | Sets the target to which you want to render the result of this Cubemap render pass. |
| `Composition Target 0` | Sets the first color target to which you want to render the result of the child render passes of this render pass. |
| `Composition Target 1` | Sets the second color target to which you want to render the result of the child render passes of this render pass. |
| `Composition Target 2` | Sets the third color target to which you want to render the result of the child render passes of this render pass. |
| `Composition Target 3` | Sets the fourth color target to which you want to render the result of the child render passes of this render pass. |
| `Cubemap Mipmap Material` | Sets the material to use to generate the mipmaps for the color Result Texture of a Cubemap Render Pass. To use the default mipmap generation, remove the property or set it to the default value ‘&lt; N… |
| `Cull Mode` | Sets the culling of the triangle faces in the rendered meshes: * Back renders the triangles whose normal points towards a Camera node. * Front renders the triangles whose normal points away from a Cam… |
| `Current Mipmap Level` | Reports the mipmap level that Kanzi is generating. Use this property in a material that you use to customize how Kanzi generates mipmaps for the composition targets of a Composition Target Render Pass… |
| `Denoiser Mode` | Temporal clamping/rejection mode: 0 - none, 1 - reject using depth min max, 2 - reject using filter |
| `Depth Compare Function` | Sets the comparison function to be used with comparison samplers of the Composition Target render pass’ depth target. |
| `Depth Compare Function` | Sets the comparison function to be used with comparison samplers of the Cubemap render pass’ depth target. |
| `Depth Format` | Sets the format of the automatically created depth render buffer used for the cubemap rendering. If this property is not set, the depth requirement and format are autodetected. |
| `Depth Mipmap Material` | Sets the material to use to generate the mipmaps for the Result Depth Texture of a Composition Target Render Pass. To use the default mipmap generation, remove the property or set it to the default va… |
| `Depth Renderbuffer Format` | Sets the format of the automatically created depth renderbuffers. When you do not set this property, Kanzi sets the depth renderbuffer format automatically to the best available format, in most cases … |
| `Depth Renderbuffer Format` | Sets the format of the automatically created depth renderbuffers. When you do not set this property, Kanzi sets the depth renderbuffer format automatically to the best available format, in most cases … |
| `Depth Target` | Sets the depth target to which you want to render the result of the child render passes of this render pass. |
| `Depth Target` | Sets the target for depth rendering for this Cubemap render pass. |
| `Depth Test Function` | Controls whether the depth test discards a fragment. |
| `Depth Texture` |  |
| `Depth Texture Format` | Sets the format of the automatically created Result Depth Texture. |
| `Depth Write Enabled` | Sets whether the render pass writes to the depth buffer. |
| `Directional Lights` | Use this property to bind the directional light set for rendering. |
| `Engine Factory Name` | The factory name for this composer. Can be used to instantiate composer or render pass from plugin. |
| `Face Update Rate` | Sets the number of cubemap faces to update each frame or at the rate that you set with the Render Pass &gt; Update Rate property. The default value is 6. |
| `Filter` | Sets the filter that the Node List render pass uses to filter or sort a list of incoming nodes. |
| `Filter Mode` | Sets how Kanzi handles accessing the texture samples of the automatically generated composition target: * Nearest takes the color from the nearest sample. * Linear interpolates color from neighboring … |
| `Filter Mode` | Sets how Kanzi handles accessing the texture samples of the automatically generated composition cubemap target: * Nearest takes the color from the nearest sample. * Linear interpolates color from neig… |
| `Frustum Culling` | Enable to disable rendering objects that are not inside the view frustum. Trades GPU rendering time for CPU cull test time. |
| `GBuffer Depth` |  |
| `GBuffer Depth` |  |
| `GBuffer Normal` |  |
| `GBuffer Normal` |  |
| `GBuffer Roughness` |  |
| `Height` | Sets the absolute height for the automatically created composition target textures. If this property is not set, the size is taken from the current composition stack state using the values of the Reso… |
| `History Certainty Threshold` |  |
| `History Depth Texture` |  |
| `Input Viewport Area` | Reports the viewport area relative to the composition space as passed from the parent render pass. To access the Input Viewport Area property fields in a binding, use: * X for the offset along the x a… |
| `Light` |  |
| `Material` | Sets to the Material that you want a Blit render pass to use to blit one or more textures. |
| `Material` | Sets the material that will be used to render all nodes rendered by this DrawObjectsWithMaterialRenderPass. |
| `Material` | Sets the material that will have all other Material Setup render pass properties set to. |
| `Material` | Sets the material that will be used to render all nodes rendered by this RaytracedReflectionRenderPass. |
| `Material` | Sets the material that will be used to render all nodes rendered by this RaytracedShadowRenderPass. |
| `Material Requirements` | Sets the material requirements required from materials selected for rendering. |
| `Minimum Unreprojected Shadow` |  |
| `Mipmap Source Texture` | Reports the texture that contains the render target texture for which Kanzi creates mipmaps. Use this property as the source texture in a material that you use to customize how Kanzi generates mipmaps… |
| `Node List` | Input node list range. Set by a binding from nearest parent node list. |
| `Object Source` | Sets the object source which collects the nodes that you want to use for ray tracing. To render all nodes in a Scene node (Root Object Source), do not set the value for this property. |
| `Object Source` | Sets the object source which collects the nodes that you want to render with this render pass. To render all nodes in a Scene node (Root Object Source), do not set the value for this property. |
| `Output Acceleration Structure` | Built acceleration structure resource. |
| `Output Denoised Shadow Mask` |  |
| `Output Directional Lights` | Kanzi uses this property to allow binding to directional light set. |
| `Output Node List` | Output node list range. Set by Node List render pass as result of filtering the Input Node List. |
| `Output Point Lights` | Kanzi uses this property to allow binding to point light set. |
| `Output Reflection Texture` |  |
| `Output Shadow Mask Texture` |  |
| `Output Spot Lights` | Kanzi uses this property to allow binding to spot light set. |
| `Output Viewport` | Viewport applied by the rendering of the render pass. |
| `Override Camera` | Sets the Camera node that you want to use to render the nodes to the composition cubemap texture. To use the default Camera node in that Scene node, do not set the value for this property. |
| `Pixel Format 0` | Sets on the GPU the target pixel format of the first automatically created composition target texture. |
| `Pixel Format 1` | Sets on the GPU the target pixel format of the second automatically created composition target texture. |
| `Pixel Format 2` | Sets on the GPU the target pixel format of the third automatically created composition target texture. |
| `Pixel Format 3` | Sets on the GPU the target pixel format of the fourth automatically created composition target texture. |
| `Point Lights` | Use this property to bind the point light set for rendering. |
