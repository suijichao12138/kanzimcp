---
name: Outline_Effect_2D
version: common
category: properties
description: Kanzi 属性参考：Outline Effect 2D
---

## Outline Effect 2D

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Content Gradient` | `OutlineEffect2D.ContentGradient` ✅ | Sets the gradient along which the content fades out: * Start sets the minimum intensity at which the content starts to fade out. * Softness sets the difference … |
| `Content Mask` | `OutlineEffect2D.ContentMask` ✅ | Sets the color that masks color components relevant to the outline calculation. The comparison value is the result of a dot product between the mask and the con… |
| `Content Threshold` | `OutlineEffect2D.ContentThreshold` ✅ | Sets the threshold at which the value Kanzi calculates using the content mask is considered valid. When the value calculated from masking the content exceeds th… |
| `Invert Content Mask` | `OutlineEffect2D.InvertContentMask` ✅ | Whether to invert the value that Kanzi calculates using content masking. |
| `Outline Color` | `OutlineEffect2D.OutlineColor` ✅ | Sets the color of the outline. |
| `Outline Inner Softness` | `OutlineEffect2D.OutlineInnerSoftness` ✅ | Sets the softness of the outline relative to its width inside the content area. For a sharp outline, set to 0. For a fade-in that takes the complete outline wid… |
| `Outline Inner Width` | `OutlineEffect2D.OutlineInnerWidth` ✅ | Sets the width of the outline in pixels inside the content area. By default, this property uses the value of the Outline Width property. |
| `Outline Method` | `OutlineEffect2D.OutlineMethod` ✅ | Sets the method for outline calculation: * Box uses box search which potentially consumes less memory but is slower. * Two-pass uses two-pass search which poten… |
| `Outline Softness` | `OutlineEffect2D.OutlineSoftness` ✅ | Sets the softness of the outline. For a sharp outline, set to 0. For a fade-in that takes the complete outline width to reach maximum value, set to 1. The defau… |
| `Outline Texture` | `OutlineEffect2D.OutlineTexture` ✅ | Sets the texture to apply to the outline. Kanzi applies to the outline only the top row of pixels from this texture. Set Outline Color to the color with which y… |
| `Outline Texture Offset` | `OutlineEffect2D.OutlineTextureOffset` ✅ | Sets the relative starting offset for sampling the outline texture. The default value is 0.0. |
| `Outline Texture Tiling` | `OutlineEffect2D.OutlineTextureTiling` ✅ | Sets the number of times the texture wraps around within the outline area. To repeat a texture, set its Wrap Mode to Repeat. The default value is 1.0 |
| `Outline Width` | `OutlineEffect2D.OutlineWidth` ✅ | Sets the width of the outline in pixels outside the content area. The default value is 4 pixels. |

