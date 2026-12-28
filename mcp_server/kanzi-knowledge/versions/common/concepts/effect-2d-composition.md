---
title: Guide — 2D effect composition
description: How to configure Blur, Mask, Outline, and Shadow Effect 2D, and compose multiple effects using Effect Stack 2D.
tags: [guide, effect-2d, blur, mask, outline, shadow, composition, stack]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

2D Effect Composition

WHEN TO USE
The user wants to add visual polish to UI elements — blur backgrounds, drop shadows, outlines, or masks. Use this when the request mentions "blur", "shadow", "outline", "glow", "mask", "frosted glass", or "effect" in the context of 2D UI.

AVAILABLE 2D EFFECTS

| Effect Type | Description | Key Properties |
|---|---|---|
| Blur Effect 2D | Gaussian blur on a node and its children | BlurRadius, Padding |
| Mask Effect 2D | Clips content to a mask texture or shape | MaskTexture, MaskType |
| Outline Effect 2D | Draws an outline around the node | OutlineColor, OutlineWidth |
| Shadow Effect 2D | Adds a drop shadow behind the node | ShadowColor, ShadowOffsetX, ShadowOffsetY, ShadowBlurRadius |

ADDING EFFECTS TO NODES
2D effects are added as node properties (components):

### Blur Effect
```
add_property(target_kind="node", node_path="RootPage/Background", property_type="BlurEffect2D")
set_property(target_kind="node", node_path="RootPage/Background",
    property_name="BlurEffect2D.BlurRadius", value=10)
set_property(target_kind="node", node_path="RootPage/Background",
    property_name="BlurEffect2D.Padding", value=20)
```

Use case: Frosted glass background behind a dialog.

### Shadow Effect
```
add_property(target_kind="node", node_path="RootPage/Card", property_type="ShadowEffect2D")
set_property(target_kind="node", node_path="RootPage/Card",
    property_name="ShadowEffect2D.ShadowColor", value="Color4(0, 0, 0, 0.3)")
set_property(target_kind="node", node_path="RootPage/Card",
    property_name="ShadowEffect2D.ShadowOffsetX", value=4)
set_property(target_kind="node", node_path="RootPage/Card",
    property_name="ShadowEffect2D.ShadowOffsetY", value=4)
set_property(target_kind="node", node_path="RootPage/Card",
    property_name="ShadowEffect2D.ShadowBlurRadius", value=8)
```

Use case: Card UI with elevation shadow.

### Outline Effect
```
add_property(target_kind="node", node_path="RootPage/Icon", property_type="OutlineEffect2D")
set_property(target_kind="node", node_path="RootPage/Icon",
    property_name="OutlineEffect2D.OutlineColor", value="Color4(0, 0.5, 1, 1)")
set_property(target_kind="node", node_path="RootPage/Icon",
    property_name="OutlineEffect2D.OutlineWidth", value=2)
```

Use case: Focus indicator, icon highlight, glow border.

### Mask Effect
```
add_property(target_kind="node", node_path="RootPage/Avatar", property_type="MaskEffect2D")
set_property(target_kind="node", node_path="RootPage/Avatar",
    property_name="MaskEffect2D.MaskType", value="Circle")
```

Use case: Circular profile picture, rounded corners, custom-shaped clip.

EFFECT STACK 2D — COMBINING MULTIPLE EFFECTS
When you need multiple effects on the same node, use Effect Stack 2D to control the order:

Effects are applied in sequence. The output of one effect becomes the input of the next. This means order matters — blur before shadow produces a softer shadow, shadow before blur produces a blurred shadow.

COMMON COMBINATIONS

| Goal | Effects (in order) | Notes |
|---|---|---|
| Frosted glass panel | Blur → (none) | Semi-transparent background + blur |
| Elevated card | Shadow → (none) | Offset shadow with soft edges |
| Glow effect | Outline (wide, transparent) → Outline (narrow, bright) | Two-pass outline for neon glow |
| Clipped content + shadow | Mask → Shadow | Mask first, then shadow on the clipped shape |
| Soft focus highlight | Blur → Outline | Blurred content with sharp outline border |

BINDING EFFECT PROPERTIES
Effect properties can be data-bound for dynamic effects:

```
// Bind blur radius to a slider
create_binding(target_kind="node", node_path="RootPage/Background",
    property_name="BlurEffect2D.BlurRadius", property_field="WHOLE_PROPERTY",
    expression="float({@../BlurSlider/SliderConcept.Value})")

// Bind shadow offset to simulate elevation
create_binding(target_kind="node", node_path="RootPage/Card",
    property_name="ShadowEffect2D.ShadowOffsetY", property_field="WHOLE_PROPERTY",
    expression="float({DataContext.Elevation}) * 2")
```

PERFORMANCE CONSIDERATIONS
- Blur is the most expensive effect — keep BlurRadius under 20 for real-time performance
- Shadow uses an extra render pass — limit to important UI elements
- Avoid stacking more than 3 effects on a single node
- Mask with complex shapes is cheaper than blur

COMMON MISTAKES
1. **Effect on invisible node**: Effects process the node's rendered output. If the node has no visible content, the effect has nothing to work on.
2. **Wrong property type name**: Use exact names like `"BlurEffect2D"`, `"ShadowEffect2D"` — not `"Blur"` or `"DropShadow"`.
3. **Blur padding too small**: If the blur clips at the edges, increase `BlurEffect2D.Padding` to extend the effect area.
4. **Shadow behind transparent node**: Shadow renders the node's silhouette. A fully transparent node produces no visible shadow.
5. **Too many effects on mobile**: For performance-critical targets, minimize effect usage and keep blur radii small.

query_knowledge: property-reference
query_knowledge: node-types
query_knowledge: binding-expressions
