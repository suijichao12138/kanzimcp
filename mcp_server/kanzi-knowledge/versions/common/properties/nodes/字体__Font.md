---
name: 字体__Font
version: common
category: properties
description: Kanzi 属性参考：字体 (Font)
---

## 字体 (Font)

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Character Spacing` | `FontStyleConcept.CharacterSpacing` ✅ | Sets the character spacing in pixels. |
| `Fixed Character Width` | `TextConcept.FixedCharacterWidth` ✅ | When set, overrides the font advance widths to make each character take a fixed amount of space specified in pixels. |
| `Font Color` | `TextConcept.FontColor` ✅ | Sets the color of the text in a 3D text node. |
| `Font Family` | `Node.FontFamily` ✅ | The font family used to render the text. |
| `Font Hinting Preference` | `TextConcept.FontHintingPreference` ✅ | Sets the hinting preference of the font. * No hinting: Render text without hinting the outlines of glyphs. * Native hinting: Prefer native hinter of the font ov… |
| `Font Material` | `TextConcept.FontMaterial` ✅ | Sets the material whose shader is used to render the text. The shader must use the ContentTexture uniform which is automatically filled with glyph data. |
| `Font Size` | `FontStyleConcept.Size` ✅ | Sets the size of the font in pixels. |
| `Font Style` | `TextConcept.FontStyle` ✅ | Sets the style of the font. |
| `Font Weight` | `TextConcept.FontWeight` ✅ | Sets the weight of the font. |
| `Fractional Character Width` | `TextConcept.FractionalCharacterWidth` ✅ | Sets whether Kanzi uses fractional or rounded character widths to lay out text. In most cases fractional widths provide the best result. However, with small fon… |
| `Line Spacing` | `TextConcept.LineSpacing` ✅ | Sets the line spacing in multiples of the normal line height of the selected font. |
| `Snap Character To Pixel` | `TextConcept.SnapCharacterToPixel` ✅ | Sets whether Kanzi positions characters in 2D rendering to the nearest pixel: * When enabled, text sharpness improves, but some characters can shift a fraction … |

