---
name: Mask_Effect_2D
version: common
category: properties
description: Kanzi 属性参考：Mask Effect 2D
---

## Mask Effect 2D

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Invert Mask` | `MaskEffect2D.InvertMask` ✅ | Whether to invert the mask so that transparent areas become opaque and opaque areas become transparent. |
| `Mask Channel` | `MaskEffect2D.MaskChannel` ✅ | Sets the texture channel to use as the input for the mask: * Alpha uses the alpha channel from the texture. This is the default. * Red uses the red color channe… |
| `Mask Height` | `MaskEffect2D.MaskHeight` ✅ | Sets the height of the mask to use in a layout. This value overrides the height of the texture that you use as the mask. |
| `Mask Horizontal Alignment` | `MaskEffect2D.MaskHorizontalAlignment` ✅ | Sets the horizontal alignment of the mask effect: * Left aligns the left edge of the mask with the left edge of the node. This is the default. * Right aligns th… |
| `Mask Offset` | `MaskEffect2D.MaskOffset` ✅ | Sets the mask offset along the X and Y axes in pixels. Kanzi applies the mask offset after stretch, alignment, and scale. |
| `Mask Scale` | `MaskEffect2D.MaskScale` ✅ | Sets the factor by which to scale the mask. Kanzi applies the scale after stretch and alignment. |
| `Mask Strength` | `MaskEffect2D.MaskStrength` ✅ | Sets the strength of the mask effect in the range from 0 to 1: * 0 disables the mask effect. * 1 applies the mask at full strength. This is the default. * Any v… |
| `Mask Stretch` | `MaskEffect2D.MaskStretch` ✅ | Sets the stretch mode of the mask effect: * None disables stretching. This is the default. * Fill stretches the mask to fill the node. * Uniform stretches the m… |
| `Mask Texture` | `MaskTexture` ✅ | Sets the texture that masks another texture or color. |
| `Mask Vertical Alignment` | `MaskEffect2D.MaskVerticalAlignment` ✅ | Sets the vertical alignment of the mask effect: * Bottom aligns the bottom edge of the mask with the bottom edge of the node. * Top aligns the top edge of the m… |
| `Mask Width` | `MaskEffect2D.MaskWidth` ✅ | Sets the width of the mask to use in a layout. This value overrides the width of the texture that you use as the mask. |
| `Use Screen Space` | `MaskEffect2D.UseScreenSpace` ✅ | Whether to layout the mask relative to the screen instead of the node. |

