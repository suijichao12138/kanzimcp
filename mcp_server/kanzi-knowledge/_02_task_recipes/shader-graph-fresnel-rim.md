---
title: Recipe — fresnel rim light
description: PBR shader graph that brightens surface edges based on the angle between view direction and surface normal. View-dependent edge glow via material.normal/viewdir + dot product.
tags: [shader-graph, recipe, pbr, fresnel, rim, view-direction, normal, emissive]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, pbr]
---
Fresnel rim light on a PBR material

Surfaces edge-on to the camera glow brighter than those facing the camera. Classic technique for highlighting silhouettes — character outlines, magic shields, emphasis on rounded edges.

The "fresnel term" is one minus the absolute dot product of surface normal and view direction. Raise it to a power to sharpen the falloff. Multiply by a rim color and add to emissive.

GRAPH TYPE: `pbr` (needs `material.normal` and `material.viewdir`, which are PBR-only)

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

WORKED EXAMPLE — cyan rim glow

User: "Create a shader graph called RimGlow with a cyan fresnel rim."

Two tool calls:

1. `create_shader_graph(name="RimGlow")`.
2. `set_shader_graph_model(name="RimGlow", model_json=<stringified JSON below>)`.

```json
{
  "id": "b8c1d4e5-6f7a-4123-9bcd-ef0123456789",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "RimGlow",
    "description": "Cyan fresnel rim light",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_basecolor": {
      "id": "node_basecolor", "type": "constants.color4", "name": "Base Color",
      "position": { "x": 100, "y": 200 },
      "properties": {
        "r": { "type": "number", "value": 0.1 },
        "g": { "type": "number", "value": 0.1 },
        "b": { "type": "number", "value": 0.12 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_roughness": {
      "id": "node_roughness", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 100, "y": 320 },
      "properties": { "a": { "type": "number", "value": 0.4 } }
    },
    "node_normal": {
      "id": "node_normal", "type": "material.normal", "name": "Normal",
      "position": { "x": 100, "y": 440 }, "properties": {}
    },
    "node_viewdir": {
      "id": "node_viewdir", "type": "material.viewdir", "name": "View Direction",
      "position": { "x": 100, "y": 540 }, "properties": {}
    },
    "node_ndotv": {
      "id": "node_ndotv", "type": "math.dot", "name": "N dot V",
      "position": { "x": 320, "y": 490 }, "properties": {}
    },
    "node_abs": {
      "id": "node_abs", "type": "math.abs", "name": "Abs",
      "position": { "x": 480, "y": 490 }, "properties": {}
    },
    "node_one": {
      "id": "node_one", "type": "constants.scalar", "name": "One",
      "position": { "x": 480, "y": 600 },
      "properties": { "a": { "type": "number", "value": 1.0 } }
    },
    "node_one_minus": {
      "id": "node_one_minus", "type": "math.subtract", "name": "1 - |N.V|",
      "position": { "x": 660, "y": 540 }, "properties": {}
    },
    "node_falloff": {
      "id": "node_falloff", "type": "constants.scalar", "name": "Falloff Exp",
      "position": { "x": 660, "y": 660 },
      "properties": { "a": { "type": "number", "value": 3.0 } }
    },
    "node_fresnel": {
      "id": "node_fresnel", "type": "math.power", "name": "Power",
      "position": { "x": 840, "y": 600 }, "properties": {}
    },
    "node_rim_color": {
      "id": "node_rim_color", "type": "constants.color3", "name": "Rim Color",
      "position": { "x": 840, "y": 720 },
      "properties": {
        "r": { "type": "number", "value": 0.2 },
        "g": { "type": "number", "value": 0.9 },
        "b": { "type": "number", "value": 1.0 }
      }
    },
    "node_rim": {
      "id": "node_rim", "type": "math.multiply", "name": "Rim",
      "position": { "x": 1040, "y": 660 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 1280, "y": 350 }, "properties": {}
    }
  },
  "edges": {
    "edge_base":    { "id": "edge_base",    "sourceNodeId": "node_basecolor",  "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_0" },
    "edge_rough":   { "id": "edge_rough",   "sourceNodeId": "node_roughness",  "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_2" },
    "edge_n":       { "id": "edge_n",       "sourceNodeId": "node_normal",     "sourcePortId": "out_0", "targetNodeId": "node_ndotv",      "targetPortId": "in_0" },
    "edge_v":       { "id": "edge_v",       "sourceNodeId": "node_viewdir",    "sourcePortId": "out_0", "targetNodeId": "node_ndotv",      "targetPortId": "in_1" },
    "edge_abs":     { "id": "edge_abs",     "sourceNodeId": "node_ndotv",      "sourcePortId": "out_0", "targetNodeId": "node_abs",        "targetPortId": "in_0" },
    "edge_one":     { "id": "edge_one",     "sourceNodeId": "node_one",        "sourcePortId": "out_0", "targetNodeId": "node_one_minus",  "targetPortId": "in_0" },
    "edge_dot_in":  { "id": "edge_dot_in",  "sourceNodeId": "node_abs",        "sourcePortId": "out_0", "targetNodeId": "node_one_minus",  "targetPortId": "in_1" },
    "edge_pow_x":   { "id": "edge_pow_x",   "sourceNodeId": "node_one_minus",  "sourcePortId": "out_0", "targetNodeId": "node_fresnel",    "targetPortId": "in_0" },
    "edge_pow_e":   { "id": "edge_pow_e",   "sourceNodeId": "node_falloff",    "sourcePortId": "out_0", "targetNodeId": "node_fresnel",    "targetPortId": "in_1" },
    "edge_rim_col": { "id": "edge_rim_col", "sourceNodeId": "node_rim_color",  "sourcePortId": "out_0", "targetNodeId": "node_rim",        "targetPortId": "in_0" },
    "edge_rim_f":   { "id": "edge_rim_f",   "sourceNodeId": "node_fresnel",    "sourcePortId": "out_0", "targetNodeId": "node_rim",        "targetPortId": "in_1" },
    "edge_emit":    { "id": "edge_emit",    "sourceNodeId": "node_rim",        "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_4" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- `math.dot(material.normal, material.viewdir)` is large near 1 when looking straight at the surface, near 0 at grazing angles.
- `math.abs` handles the convention difference between view-direction outward vs inward (the engine's `viewDir` is from camera toward surface, so the dot is naturally negative looking at a front face — abs canonicalizes).
- `1 - |N·V|` inverts: bright at edges, dark in the centre.
- `math.power(x, falloff)` sharpens the edge — higher exponent = thinner rim. 3.0 is a moderate default; try 5–10 for a thin glow, 1–2 for a soft halo.
- Multiply the resulting float by `constants.color3` (vec3-float multiply) to colour the rim, then write into the emissive port.

VARIATIONS
- **Pulsing rim:** combine with the emissive-glow pulse pattern — multiply the rim term by `abs(sin(time*freq))` before colouring.
- **Inverted (highlight centre):** drop the `1 -` subtract; the dot product itself peaks on front-facing surfaces.
- **Wider falloff:** lower the exponent (1.0 = linear).

CAVEATS
- View-dependent only. This is _not_ cel-shading or NdotL ramping (which would require a light direction the catalog doesn't expose). See `shader-graph-authoring-limits` for which lighting effects require engine-side support.
- A glancing-angle highlight without an emissive boost looks like specular — try this only on materials with `roughness > 0.3` or the specular highlight will compete with the rim visually.
- **Fresnel needs curved geometry to be visible.** On a flat Plane viewed head-on, the surface normal is anti-parallel to the view direction everywhere, so `|N·V| ≈ 1` and the fresnel term is ~0 across the whole surface — the result renders pure black (or near-black with the dark base color this recipe uses). Test fresnel on a Sphere, Cylinder, or imported 3D mesh where the normal varies across the surface. If the user reports "the plane is just black," **the chain is working correctly** — explain the geometry constraint and suggest they apply the material to a curved object.
- The recipe's base color is intentionally dark (`0.1, 0.1, 0.12`) to make the cyan rim pop. The downside: when fresnel = 0 and there's no scene lighting, the surface gives no visual feedback that the material is applied. For quick sanity-checking on a flat surface, raise the base color temporarily (e.g., `0.4, 0.4, 0.4`) so you can confirm the assignment landed, then dim it back for production.
- PBR materials need at least one light source for the base color to render anything beyond black. Without lighting, only the emissive (rim) contribution will appear — and on a flat plane that's effectively nothing.
