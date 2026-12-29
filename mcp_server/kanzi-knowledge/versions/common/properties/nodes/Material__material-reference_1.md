---
name: Material__material-reference_1
version: common
category: properties
description: Kanzi 属性参考（分片 1/2）：Material__material-reference
---


## Material（`material-reference`）

**属性 145 个（完整清单）**

### 属性

| 属性 | 说明 |
|------|------|
| `A` | Tonemapping parameter A. |
| `Alpha Cutoff` | Sets the cutoff threshold for alpha cutting. If the alpha value is less than the value of this property, Kanzi discards the fragment. The default value is 0.5. |
| `Ambient Color` | Sets the color of the material when lights are not present. Use the Intensity (I) property field to adjust the exposure of the color. |
| `Ambient Occlusion Blur Direction` | Blur direction of the ambient occlusion bilateral blur. |
| `Ambient Occlusion Focal Length` | HBAO input property for focal length. |
| `Ambient Occlusion LinMAD` | HBAO input property for LinMAD uniform. |
| `Ambient Occlusion Radius` | Screen-space ambient occlusion (SSAO) effect radius. Used to calculate the SSAO texture. |
| `Ambient Occlusion Strength` | Screen-space ambient occlusion (SSAO) strength. Used to calculate the SSAO texture. |
| `Ambient Occlusion UV to View A` | HBAO input property for UVToViewA uniform. |
| `Ambient Occlusion UV to View B` | HBAO input property for UVToViewB uniform. |
| `Amount` | Sets the chromatic aberration amount. |
| `B` | Tonemapping parameter B. |
| `Base Color Factor` | Sets the base color for the material. |
| `Base Color Texture` | Sets the texture that contains the base color for the material. Use the Base Color Factor property to filter the value from this texture. |
| `Blend Intensity` | Controls the intensity of materials that are blended on top of an existing color. Attached property enables overriding of the blend intensity of the used materials at render pass or object node level. |
| `Blend Mode` | Sets how to combine the color and alpha values of pixels in one layer or image with those in the underlying layer or image. |
| `Bloom Intensity` | Bloom intensity for the material. |
| `Bloom Intensity Texture` | Sets the bloom intensity texture. |
| `Bloom Radius` | Bloom radius for the material. |
| `Blur Direction` | Sets the direction for the blur. |
| `Blur Radius` | Blur radius for the material. |
| `BRDF Lookup Table` | Gets the Bidirectional Reflectance Distribution Function (BRDF) lookup table for the material. The BRDF table is a texture that contains precomputed information about how light reflects off a material… |
| `Brush Color` | Color for brush. Set alpha to 0 to disable brush. |
| `Brush Horizontal Tiling` | Horizontal Tiling for the brush. Affects the scale of texture coordinates. |
| `Brush Modulate Color` | Modulation color for brush. Effects brush rendering that needs color modulation. |
| `Brush Texture` | Texture for brush. |
| `Brush Vertical Tiling` | Vertical Tiling for the brush. Affects the scale of texture coordinates. |
| `C` | Tonemapping parameter C. |
| `Calculated Offset` | Reports the current relative offset of an item in the Grid List Box in proportional range [0, 1]. |
| `Calculated Offset` | Reports the current offset of an item in a Trajectory Layout in the proportional range [0, 1]. |
| `Clear Coat Normal Scale` | Sets the clear coat normal scale for the material. Use the scale to set the intensity of the Clear Coat Normal Texture. |
| `Clear Coat Normal Texture` | Sets the texture that contains a clear coat normal map for the material. Use the Clear Coat Normal Scale property to scale the texture value. |
| `Clear Coat Roughness Factor` | Sets the roughness of the outer clear coat layer for the material: 0 represents a smooth, glossy surface, and 1 represents a rough, diffuse surface. |
| `Clear Coat Roughness Texture` | Sets the texture that contains a clear coat roughness map for the material. Kanzi reads the roughness from the Green channel of the texture. Use the Clear Coat Roughness Factor property to scale the r… |
| `Clear Coat Strength Factor` | Sets the clear coat strength for the material: 0 represents a material with no clear coat, and 1 represents a full strength clear coat. |
| `Clear Coat Strength Texture` | Sets the texture that contains a clear coat strength map for the material. Kanzi reads the strength from the Red channel of the texture. Use the Clear Coat Strength Factor property to scale the streng… |
| `Cubemap Texture` | Sets the cubemap texture you want the Blit render pass to blit. |
| `Custom Asset Thumbnail` | When enabled, the asset will have selected image as thumbnail instead of the generated one. |
| `D` | Tonemapping parameter D. |
| `Description` | Add a description of the purpose of this item. To export descriptions to a plain text file, select File &gt; Export &gt; Export Descriptions. When you export the kzb file, this description is not incl… |
| `Detail Base Color Factor` | Sets the detail base color for the material. The detail base color is alpha blended with the standard base color. |
| `Detail Base Color Texture` | Sets the detail texture that contains the base color for the material. Use the Detail Base Color Factor property to filter the value from this texture. The detail base color is alpha blended with the … |
| `Detail Clear Coat Normal Scale` | Sets the detail clear coat normal scale for the material. Use the scale to set the intensity of the Detail Clear Coat Normal Texture. |
| `Detail Clear Coat Normal Texture` | Sets the detail texture that contains a clear coat normal map for the material. Use the Detail Clear Coat Normal Scale property to scale the texture value. |
| `Detail Clear Coat Roughness Texture` | Sets the detail texture that contains a clear coat roughness map for the material. Use the Clear Coat Roughness Factor and Clear Coat Roughness Texture properties to scale the roughness from this text… |
| `Detail Clear Coat Strength Texture` | Sets the detail texture that contains a clear coat strength map for the material. Kanzi reads the strength from the Red channel of the texture. Use the Clear Coat Strength Factor and Clear Coat Streng… |
| `Detail Diffuse Color Factor` | Sets the detail diffuse color for the material. Kanzi alpha blends the detail diffuse color with the standard diffuse color. |
| `Detail Diffuse Color Texture` | Sets the detail texture that contains the diffuse color for the material. Use the Detail Diffuse Color Factor property to filter the value from this texture. Kanzi alpha blends the detail diffuse colo… |
| `Detail Emissive Factor` | Sets the color of the light that is emitted from a detail texture for the material. Use the Intensity (I) property field to adjust the brightness of the light. This color affects the local material re… |
| `Detail Emissive Texture` | Sets the detail texture that contains the light emitted from the material. Use the Detail Emissive Factor property to scale the value from this texture. Use the Detail Texture Tiling and Detail Textur… |
| `Detail Glossiness Texture` | Sets the detail texture that contains a glossiness map for the material. Kanzi reads the glossiness from the Alpha channel of this texture. Use the Glossiness Factor and Glossiness Texture properties … |
| `Detail Metallic Texture` | Sets the detail texture that contains a metallic map for the material. Kanzi reads the metalness from the Blue channel of this texture. Use the Metallic Factor and Metallic Texture properties to scale… |
| `Detail Normal Scale` | Sets the detail normal scale for the material. Use the scale to set the intensity of the Detail Normal Texture. |
| `Detail Normal Texture` | Sets the detail texture that contains a normal map for the material. Use the Detail Normal Scale property to scale the texture value. |
| `Detail Occlusion Strength` | Sets the detail occlusion strength for the material. Use the strength to set the intensity of the Detail Occlusion Texture. |
| `Detail Occlusion Texture` | Sets the detail texture that contains an occlusion map for the material. Kanzi reads the occlusion from the Red channel of this texture. Use the Detail Occlusion Strength property to scale the occlusi… |
| `Detail Roughness Texture` | Sets the detail texture that contains a roughness map for the material. Kanzi reads the roughness from the Green channel of the texture. Use the Roughness Factor and Roughness Texture properties to sc… |
| `Detail Specular Color Factor` | Sets the detail specular color for the material. Kanzi alpha blends the detail specular color with the standard specular color. |
| `Detail Specular Color Texture` | Sets the detail texture that contains the specular color for the material. Use the Detail Specular Color Factor property to filter the value from this texture. Kanzi alpha blends the detail specular c… |
| `Detail Texture Offset` | Sets the detail texture offset for the material. Kanzi adds this value to the UVs to produce a second set of detail UVs to use for all detail texture properties. |
| `Detail Texture Tiling` | Sets the detail texture tiling factor for the material. Kanzi multiplies this value by the UVs to produce a second set of detail UVs to use for all detail texture properties. |
| `Diffuse Color` | Sets the color of the material when it is lit by a light. |
| `Diffuse Color Factor` | Sets the diffuse color for the material. |
| `Diffuse Color Texture` | Sets the texture that contains the diffuse color for the material. Use the Diffuse Color Factor property to filter the value from this texture. |
| `Directional Light` | Directional light settings |
| `Directional Light View Projection` | The premultiplied projection view matrix of a directional light. |
| `Directional Shadow Map` | Depth map used to calculate directional shadows. |
| `Disable KZB Export` | Disables the exporting of the item into KZB. Can be used for, e.g. letting items out from certain profiles. The disabled items are always included in preview. |
| `Dithering Amount` | Sets the chromatic aberration dithering amount. |
| `E` | Tonemapping parameter E. |
| `Emissive Color` | Sets the color of the light that is emitted from the material surface. |
| `Emissive Factor` | Sets the color of the light that is emitted from the material. Use the Intensity (I) property field to adjust the brightness of the light. This color affects the local material rendering, but the ligh… |
| `Emissive Texture` | Sets the texture that contains the light emitted from the material. Use the Emissive Factor property to scale the value from this texture. |
| `Environment Ambient Factor` | Sets the strength of the cubemap texture to use for ambient environment light. Use the Environment Ambient Texture property to set the cubemap texture. The ambient environment light affects diffuse li… |
| `Environment Ambient Texture` | Sets the cubemap to use for the ambient environment light for the material. This cubemap affects the diffuse lighting during image based lighting. Use the Environment Ambient Factor property to set th… |
| `Environment Reflection Factor` | Sets the strength of the cubemap texture to use for specular environment light. Use the Environment Reflection Texture property to set the cubemap texture. The specular environment light affects refle… |
