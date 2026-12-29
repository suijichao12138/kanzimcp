---
name: Material__material-reference_2
version: common
category: properties
description: Kanzi 属性参考（分片 2/2）：Material__material-reference
---

| `Environment Reflection Texture` | Sets the cubemap to use for the specular environment light for the material. This cubemap affects reflective lighting during image based lighting. Use the Environment Reflection Factor property to set… |
| `Export in Asset Package` | When enabled, this item is exported into asset package if this project is saved as one. |
| `Exposure` | Sets the exposure compensation for the material. The exposure compensation emulates camera exposure by controlling the total amount of light rendered. Use a negative value to darken the rendered image… |
| `F` | Tonemapping parameter F. |
| `Font Color` | ⚠️ 只能给 Text Block 3D 文本设颜色；不能设置 Text Block 2D 的颜色（2D 用 Node2D.ForegroundBrush）。 |
| `Global Ambient Color` | Sets the color that is multiplied automatically with the Ambient property of the materials in the scene. Use the Intensity (I) property field to adjust the exposure of the color. |
| `Glossiness Factor` | Sets the glossiness of the material: 0 represents a rough, diffuse surface, and 1 represents a smooth, glossy surface. |
| `Glossiness Texture` | Sets the texture that contains a glossiness map for the material. Kanzi reads the glossiness from the Alpha channel of this texture. Use the Glossiness Factor property to scale the glossiness from thi… |
| `Grading Color Highlight` | Sets the color grading highlight color. |
| `Grading Color Midtone` | Sets the color grading midtone color. |
| `Grading Color Shadow` | Sets the color grading shadow color. |
| `Grading Highlight Range` | Sets the luminance range where the highlight color is applied. |
| `Grading Hue Saturation Value` | Sets the HSV adjustment for the input color. |
| `Grading Shadow Range` | Sets the luminance range where the shadow color is applied. |
| `Inner Distance` | Sets the distnace range where the vignette color transition starts. |
| `Is Used by Code` | Whether or not the application code uses this asset. Used for determining unused assets. |
| `Keep Alive Behavior` | The keep-alive behavior of this resource. Can be used to deny unloading of the resource. |
| `Mask Texture` | Sets the texture that masks another texture or color. |
| `Mask Texture Offset` | Sets an offset for mask in materials. |
| `Mask Texture Tiling` | Determines the number of times a mask is presented in a material |
| `Metallic Factor` | Sets the metalness of the material: 0 represents a non-metallic or dielectric object, and 1 represents a metallic object. |
| `Metallic Texture` | Sets the texture that contains a metallic map for the material. Kanzi reads the metalness from the Blue channel of this texture. Use the Metallic Factor property to scale the value from this texture. |
| `Morph Data Texture` | Data texture to use for storing morph data when the are are too many targets to use regular attribute channels. |
| `Morphing` | Add morph weights to Model3D to enable Morphing. |
| `Normal Scale` | Sets the normal scale for the material. Use the scale to set the intensity of the Normal Texture. |
| `Normal Texture` | Sets the texture that contains a normal map for the material. Use the Normal Scale property to scale the texture value. |
| `Occlusion Render Strength` | Sets the SSAO strength for the material. Use the strength to set the intensity of the SSAO Texture. |
| `Occlusion Render Texture` | Sets the texture that contains a SSAO computed for the scene. Use the Occlusion Render Strength property to scale the strength of the SSAO. |
| `Occlusion Strength` | Sets the occlusion strength for the material. Use the strength to set the intensity of the Occlusion Texture. |
| `Occlusion Texture` | Sets the texture that contains an occlusion map for the material. Use the Occlusion Strength property to scale the occlusion from the texture. |
| `Opacity` | Opacity of the node. |
| `Outer Color` | Sets the vignette color. |
| `Outer Distance` | Sets the distnace range where the vignette color transition ends. |
| `Planar Reflection Map` | Rendered texture for planar reflections. |
| `Planar Reflection View Projection` | The premultiplied projection view matrix for planar reflections. |
| `Point Light` | Point light settings |
| `Point Shadow Map` | Depth cubemap used to calculate point light shadows. |
| `Point Shadow Near Far` | Sets the near &amp; far values used for point shadow calculations. |
| `Roughness Factor` | Sets the roughness of the material: 0 represents a smooth, glossy surface, and 1 represents a rough, diffuse surface. |
| `Roughness Texture` | Sets the texture that contains a roughness map for the material. Kanzi reads the roughness from the Green channel of the texture. Use the Roughness Factor property to scale the roughness from this tex… |
| `Show Material Debug Objects` | When enabled, Kanzi Studio does not hide material debug objects. |
| `Specular Anti-Aliasing Strength` | Sets the strength of the specular anti-aliasing effect. Higher value results in blurrier specular highlights. For no specular anti-aliasing, set the value to 0. For full specular anti-aliasing, set th… |
| `Specular Anti-Aliasing Threshold` | Sets the upper limit for the amount of specular anti-aliasing effect to apply. The default value is 0.18. |
| `Specular Color` | Sets the color of the specular reflection. |
| `Specular Color Factor` | Sets the specular color for the material. |
| `Specular Color Texture` | Sets the texture that contains the specular color for the material. Use the Specular Color Factor property to filter the value from this texture. |
| `Specular Exponent` | Sets the size of the specular highlight. |
| `Spot Light` | Spot light settings |
| `Spot Light View Projection` | The premultiplied projection view matrix of a spot light. |
| `Spot Shadow Map` | Depth map used to calculate spot shadows. |
| `Texture` | Sets the texture of the material. |
| `Texture 0` | Sets the first texture you want the Blit render pass to blit. |
| `Texture 1` | Sets the second texture you want the Blit render pass to blit. |
| `Texture 2` | Sets the third texture you want the Blit render pass to blit. |
| `Texture 3` | Sets the fourth texture you want the Blit render pass to blit. |
| `Texture 4` | Sets the fifth texture you want the Blit render pass to blit. |
| `Texture 5` | Sets the sixth texture you want the Blit render pass to blit. |
| `Texture 6` | Sets the seventh texture you want the Blit render pass to blit. |
| `Texture 7` | Sets the eighth texture you want the Blit render pass to blit. |
| `Texture 8` | Sets the ninth texture you want the Blit render pass to blit. |
| `Texture 9` | Sets the tenth texture you want the Blit render pass to blit. |
| `Texture Offset` | Sets an offset for texture in materials. |
| `Texture Tiling` | Determines the number of times a texture is presented in a material. |
| `Tone Map Linear Scale` | Sets the scale for the linear tonemap option for the material. When linear tonemapping is used, Kanzi divides all output color by the value of this property. |
| `Transition Phase` | The phase of the transition. For example, use for pixel-based effects. |
| `Use Intensity Texture` | Enable or disable the use of the Bloom Intensity texture property. |
| `Visibility Across Projects` | Sets whether this resource is available to referencing projects: * Project setting uses the value of the Resource Visibility Across Projects property of the project. * Private makes the resource avail… |
| `Visible Amount in Parent` | Sets the amount the node is inside its parent. Use the value of this property in shaders to implement fades. Calculated by the parent node. |
| `White Scale` | Sets the value that will be tonemapped to pure white. |



