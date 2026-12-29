---
name: Render_Pass__render-pass-reference_2
version: common
category: properties
description: Kanzi 属性参考（分片 2/2）：Render_Pass__render-pass-reference
---

| `Polygon Depth Offset` | Sets the polygon depth offset to apply to the element that the Pipeline State render pass renders: * Derivative multiplier sets the multiplier for the depth change derivative for the fragment. * Const… |
| `Previous Camera Matrix` | Camera matrix from the previous frame, used for velocity buffer calculation. |
| `Previous Projection Matrix` | Projection matrix from the previous frame, used for velocity buffer calculation. |
| `Ray Maximum Trace Distance` |  |
| `Ray Maximum Trace Distance` |  |
| `Raytraced Reflection Maximum Roughness` |  |
| `Reflection Resolution Scale` |  |
| `Reproject Depth Sensitivity` |  |
| `Resolution` | Sets the dimensions of the automatically created composition cubemap target textures. The default value is 64. |
| `Resolution Divisor` | Sets the resolution divisor for the automatically created composition target textures. Together with the Resolution Multiplier property, this property sets the size of the composition target in relati… |
| `Resolution Multiplier` | Sets the resolution multiplier for the automatically created composition target textures. Together with the Resolution Divisor property, this property sets the size of the composition target in relati… |
| `Resolve Immediately` | Whether to resolve multisamples and generate mipmaps for the composition target texture immediately after rendering. By default, the Composition Target render pass resolves multisamples and generates … |
| `Resolve Immediately` | Whether to generate mipmaps for the composition target texture immediately after rendering. By default the Cubemap render pass generates mipmaps immediately. When you continue rendering to the composi… |
| `Result Depth Texture` | The depth texture to which the Composition Target render pass renders its content. |
| `Result Depth Texture` | The cubemap depth texture to which the Cubemap render pass renders its content. |
| `Result Texture` | The result cubemap texture that was rendered to by the Cubemap render pass. |
| `Result Texture 0` | The first color texture to which the Composition Target render pass renders its content. |
| `Result Texture 1` | The second color texture to which the Composition Target render pass renders its content. |
| `Result Texture 2` | The third color texture to which the Composition Target render pass renders its content. |
| `Result Texture 3` | The fourth color texture to which the Composition Target render pass renders its content. |
| `Scissor Area` | Sets the scissor test in the current rendering Viewport 2D node. You can define the scissor in either relative or absolute coordinates, the default is relative. Use the Scissor Mode property to set th… |
| `Scissor Mode` | Sets the scissor test coordinate mode. |
| `Shadow Map Resolution Scale` |  |
| `Shadow Mask` |  |
| `Shadow Projection Fitting Enabled` | Controls how the directional light shadow projection is calculated Enabling this will fit the lights projection to the area covered by the main camera. |
| `Shadow Projection Margin` | Use to add extra margin by scaling the area of the projection |
| `Shadow Projection Range` | Use to limit the projection to a smaller proportional slice (X: near, Y: far) of the main camera frustum. For example if X: 0.0, Y: 0.5 means only the closest half of the camera frustum is guaranteed … |
| `Sorting Order` | Sets the sorting order for render entries. |
| `Spot Lights` | Use this property to bind the spot light set for rendering. |
| `Stencil Fail Operation` | Sets the operation that the render pass performs when the stencil test fails. |
| `Stencil Function Mask` | Sets a mask on which the AND operation is executed with both the reference value and the stored stencil value when the test is done. |
| `Stencil Function Reference Value` | Sets the reference value for the stencil test. |
| `Stencil Pass Depth Fail Operation` | Sets the operation that the render pass performs when the stencil test passes, but the depth test fails. |
| `Stencil Pass Depth Pass Operation` | Sets the operation that the render pass performs when both, the stencil and the depth test, pass. |
| `Stencil Test Function` | Controls whether the stencil test discards a fragment. |
| `Stencil Write Enabled` | Sets whether to enable writing to the stencil buffer. |
| `Update Rate` | Sets the rate at which to render the render pass. To render every frame, set to 1. To render every second frame, set to 2, and so on. To render only once, set to 0. |
| `Update Rate Offset` | Sets a frame offset to the rendering rate that you set with the Update Rate property. This lets you cascade multiple updating render passes to different frames. |
| `Velocity Texture` |  |
| `Viewport Area` | Modifies the current rendering Viewport node. You can define the Viewport in either relative or absolute coordinates, the default is relative. Use the Viewport Mode property to set the coordinate type… |
| `Viewport Mode` | Sets the coordinate type for the Viewport node. |
| `Width` | Sets the absolute width for the automatically created composition target textures. If this property is not set, the size is taken from the current composition stack state using the values of the Resol… |



