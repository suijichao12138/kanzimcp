---
name: Material_1
version: common
category: properties
description: Kanzi 属性参考（分片 1/2）：Material
---


## Material

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Alpha Cutoff` | `AlphaCutoff` ✅ | Sets the cutoff threshold for alpha cutting. If the alpha value is less than the value of this property, Kanzi discards the fragment. The default value is 0.5. |
| `Ambient Color` | `AmbientColor` ✅ | Sets the color of the material when lights are not present. Use the Intensity (I) property field to adjust the exposure of the color. |
| `Base Color Factor` | `BaseColorFactor` ✅ | Sets the base color for the material. |
| `Base Color Texture` | `BaseColorTexture` ✅ | Sets the texture that contains the base color for the material. Use the Base Color Factor property to filter the value from this texture. |
| `Blend Intensity` | `BlendIntensity` ✅ | Controls the intensity of materials that are blended on top of an existing color. Attached property enables overriding of the blend intensity of the used materi… |
| `Blend Mode` | `BlendMode` ✅ | Sets how to combine the color and alpha values of pixels in one layer or image with those in the underlying layer or image. |
| `BRDF Lookup Table` | `BRDFLookupTable` ✅ | Gets the Bidirectional Reflectance Distribution Function (BRDF) lookup table for the material. The BRDF table is a texture that contains precomputed information… |
| `Clear Coat Normal Scale` | `ClearCoatNormalScale` ✅ | Sets the clear coat normal scale for the material. Use the scale to set the intensity of the Clear Coat Normal Texture. |
| `Clear Coat Normal Texture` | `ClearCoatNormalTexture` ✅ | Sets the texture that contains a clear coat normal map for the material. Use the Clear Coat Normal Scale property to scale the texture value. |
| `Clear Coat Roughness Factor` | `ClearCoatRoughnessFactor` ✅ | Sets the roughness of the outer clear coat layer for the material: 0 represents a smooth, glossy surface, and 1 represents a rough, diffuse surface. |
| `Clear Coat Roughness Texture` | `ClearCoatRoughnessTexture` ✅ | Sets the texture that contains a clear coat roughness map for the material. Kanzi reads the roughness from the Green channel of the texture. Use the Clear Coat … |
| `Clear Coat Strength Factor` | `ClearCoatStrengthFactor` ✅ | Sets the clear coat strength for the material: 0 represents a material with no clear coat, and 1 represents a full strength clear coat. |
| `Clear Coat Strength Texture` | `ClearCoatStrengthTexture` ✅ | Sets the texture that contains a clear coat strength map for the material. Kanzi reads the strength from the Red channel of the texture. Use the Clear Coat Stre… |
| `Cubemap Color` | `CubemapColor` ✅ | （官方无描述） |
| `Detail Base Color Factor` | `DetailBaseColorFactor` ✅ | Sets the detail base color for the material. The detail base color is alpha blended with the standard base color. |
| `Detail Base Color Texture` | `DetailBaseColorTexture` ✅ | Sets the detail texture that contains the base color for the material. Use the Detail Base Color Factor property to filter the value from this texture. The deta… |
| `Detail Clear Coat Normal Scale` | `DetailClearCoatNormalScale` ✅ | Sets the detail clear coat normal scale for the material. Use the scale to set the intensity of the Detail Clear Coat Normal Texture. |
| `Detail Clear Coat Normal Texture` | `DetailClearCoatNormalTexture` ✅ | Sets the detail texture that contains a clear coat normal map for the material. Use the Detail Clear Coat Normal Scale property to scale the texture value. |
| `Detail Clear Coat Roughness Texture` | `DetailClearCoatRoughnessTexture` ✅ | Sets the detail texture that contains a clear coat roughness map for the material. Use the Clear Coat Roughness Factor and Clear Coat Roughness Texture properti… |
| `Detail Clear Coat Strength Texture` | `DetailClearCoatStrengthTexture` ✅ | Sets the detail texture that contains a clear coat strength map for the material. Kanzi reads the strength from the Red channel of the texture. Use the Clear Co… |
| `Detail Diffuse Color Factor` | `DetailDiffuseColorFactor` ✅ | Sets the detail diffuse color for the material. Kanzi alpha blends the detail diffuse color with the standard diffuse color. |
| `Detail Diffuse Color Texture` | `DetailDiffuseColorTexture` ✅ | Sets the detail texture that contains the diffuse color for the material. Use the Detail Diffuse Color Factor property to filter the value from this texture. Ka… |
| `Detail Emissive Factor` | `DetailEmissiveFactor` ✅ | Sets the color of the light that is emitted from a detail texture for the material. Use the Intensity (I) property field to adjust the brightness of the light. … |
| `Detail Emissive Texture` | `DetailEmissiveTexture` ✅ | Sets the detail texture that contains the light emitted from the material. Use the Detail Emissive Factor property to scale the value from this texture. Use the… |
| `Detail Glossiness Texture` | `DetailGlossinessTexture` ✅ | Sets the detail texture that contains a glossiness map for the material. Kanzi reads the glossiness from the Alpha channel of this texture. Use the Glossiness F… |
| `Detail Metallic Texture` | `DetailMetallicTexture` ✅ | Sets the detail texture that contains a metallic map for the material. Kanzi reads the metalness from the Blue channel of this texture. Use the Metallic Factor … |
| `Detail Normal Scale` | `DetailNormalScale` ✅ | Sets the detail normal scale for the material. Use the scale to set the intensity of the Detail Normal Texture. |
| `Detail Normal Texture` | `DetailNormalTexture` ✅ | Sets the detail texture that contains a normal map for the material. Use the Detail Normal Scale property to scale the texture value. |
| `Detail Occlusion Strength` | `DetailOcclusionStrength` ✅ | Sets the detail occlusion strength for the material. Use the strength to set the intensity of the Detail Occlusion Texture. |
| `Detail Occlusion Texture` | `DetailOcclusionTexture` ✅ | Sets the detail texture that contains an occlusion map for the material. Kanzi reads the occlusion from the Red channel of this texture. Use the Detail Occlusio… |
| `Detail Roughness Texture` | `DetailRoughnessTexture` ✅ | Sets the detail texture that contains a roughness map for the material. Kanzi reads the roughness from the Green channel of the texture. Use the Roughness Facto… |
| `Detail Specular Color Factor` | `DetailSpecularColorFactor` ✅ | Sets the detail specular color for the material. Kanzi alpha blends the detail specular color with the standard specular color. |
| `Detail Specular Color Texture` | `DetailSpecularColorTexture` ✅ | Sets the detail texture that contains the specular color for the material. Use the Detail Specular Color Factor property to filter the value from this texture. … |
| `Detail Texture Offset` | `DetailTextureOffset` ✅ | Sets the detail texture offset for the material. Kanzi adds this value to the UVs to produce a second set of detail UVs to use for all detail texture properties… |
| `Detail Texture Tiling` | `DetailTextureTiling` ✅ | Sets the detail texture tiling factor for the material. Kanzi multiplies this value by the UVs to produce a second set of detail UVs to use for all detail textu… |
| `Diffuse Color` | `DiffuseColor` ✅ | Sets the color of the material when it is lit by a light. |
| `Diffuse Color Factor` | `DiffuseColorFactor` ✅ | Sets the diffuse color for the material. |
| `Diffuse Color Texture` | `DiffuseColorTexture` ✅ | Sets the texture that contains the diffuse color for the material. Use the Diffuse Color Factor property to filter the value from this texture. |
| `Emissive Color` | `EmissiveColor` ✅ | Sets the color of the light that is emitted from the material surface. |
| `Emissive Factor` | `EmissiveFactor` ✅ | Sets the color of the light that is emitted from the material. Use the Intensity (I) property field to adjust the brightness of the light. This color affects th… |
| `Emissive Texture` | `EmissiveTexture` ✅ | Sets the texture that contains the light emitted from the material. Use the Emissive Factor property to scale the value from this texture. |
| `Environment Ambient Factor` | `EnvironmentAmbientFactor` ✅ | Sets the strength of the cubemap texture to use for ambient environment light. Use the Environment Ambient Texture property to set the cubemap texture. The ambi… |
| `Environment Ambient Texture` | `EnvironmentAmbientTexture` ✅ | Sets the cubemap to use for the ambient environment light for the material. This cubemap affects the diffuse lighting during image based lighting. Use the Envir… |
| `Environment Reflection Factor` | `EnvironmentReflectionFactor` ✅ | Sets the strength of the cubemap texture to use for specular environment light. Use the Environment Reflection Texture property to set the cubemap texture. The … |
| `Environment Reflection Texture` | `EnvironmentReflectionTexture` ✅ | Sets the cubemap to use for the specular environment light for the material. This cubemap affects reflective lighting during image based lighting. Use the Envir… |
| `Exposure` | `Exposure` ✅ | Sets the exposure compensation for the material. The exposure compensation emulates camera exposure by controlling the total amount of light rendered. Use a neg… |
| `Global Ambient Color` | `GlobalAmbientColor` ✅ | Sets the color that is multiplied automatically with the Ambient property of the materials in the scene. Use the Intensity (I) property field to adjust the expo… |
| `Glossiness Factor` | `GlossinessFactor` ✅ | Sets the glossiness of the material: 0 represents a rough, diffuse surface, and 1 represents a smooth, glossy surface. |
| `Glossiness Texture` | `GlossinessTexture` ✅ | Sets the texture that contains a glossiness map for the material. Kanzi reads the glossiness from the Alpha channel of this texture. Use the Glossiness Factor p… |
| `Glyph Texture` | `GlyphTexture` ✅ | （官方无描述） |
| `Mask Texture` | `MaskTexture` ✅ | Sets the texture that masks another texture or color. |
| `Mask Texture Offset` | `MaskTextureOffset` ✅ | Sets an offset for mask in materials. |
| `Mask Texture Tiling` | `MaskTextureTiling` ✅ | Determines the number of times a mask is presented in a material |
| `Metallic Factor` | `MetallicFactor` ✅ | Sets the metalness of the material: 0 represents a non-metallic or dielectric object, and 1 represents a metallic object. |
| `Metallic Texture` | `MetallicTexture` ✅ | Sets the texture that contains a metallic map for the material. Kanzi reads the metalness from the Blue channel of this texture. Use the Metallic Factor propert… |
| `Normal Scale` | `NormalScale` ✅ | Sets the normal scale for the material. Use the scale to set the intensity of the Normal Texture. |
| `Normal Texture` | `NormalTexture` ✅ | Sets the texture that contains a normal map for the material. Use the Normal Scale property to scale the texture value. |
| `Occlusion Strength` | `OcclusionStrength` ✅ | Sets the occlusion strength for the material. Use the strength to set the intensity of the Occlusion Texture. |
| `Occlusion Texture` | `OcclusionTexture` ✅ | Sets the texture that contains an occlusion map for the material. Use the Occlusion Strength property to scale the occlusion from the texture. |
