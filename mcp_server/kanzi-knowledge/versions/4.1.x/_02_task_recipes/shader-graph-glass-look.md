---
title: Recipe — glass-look PBR material
description: PBR shader graph that visually mimics glass via low roughness, high metalness, and a fresnel-driven emissive boost. Real see-through transparency requires engine-side blend configuration in addition to this graph.
tags: [shader-graph, recipe, pbr, glass, fresnel, transparency, alpha]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, pbr, node_basecolor, node_rim_color, node_roughness, node_falloff]
---
Glass-look PBR material

A reflective, edge-bright surface that reads as "glass" at a glance. Combines low roughness (sharp reflections), high metalness (reflective treatment), and a fresnel rim that boosts emissive at grazing angles.

> **Caveat — read first.** This is _glass-look_, not _glass_. The PBR shader graph can _compute_ an alpha value, but true see-through transparency requires engine-side blend mode + render-pass ordering, which are configured outside the graph (on the material asset / render pass). If the user wants the surface to actually be transparent, follow this recipe AND tell them to enable alpha blending on the resulting material in the Properties panel. See `shader-graph-authoring-limits` for the boundary.

GRAPH TYPE: `pbr`

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

WORKED EXAMPLE — clear glass with fresnel rim

User: "Make a shader graph called Glass that looks like clear glass."

Two tool calls:

1. `create_shader_graph(name="Glass")`.
2. `set_shader_graph_model(name="Glass", model_json=<stringified JSON below>)`.

```json
{
  "id": "e1f4a7b8-9cad-4456-cdef-1234567890ab",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "Glass",
    "description": "Glass-look PBR (no true transparency)",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_basecolor": {
      "id": "node_basecolor", "type": "constants.color4", "name": "Base Color",
      "position": { "x": 100, "y": 200 },
      "properties": {
        "r": { "type": "number", "value": 0.85 },
        "g": { "type": "number", "value": 0.9 },
        "b": { "type": "number", "value": 1.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_metalness": {
      "id": "node_metalness", "type": "constants.scalar", "name": "Metallic",
      "position": { "x": 100, "y": 320 },
      "properties": { "a": { "type": "number", "value": 0.9 } }
    },
    "node_roughness": {
      "id": "node_roughness", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 100, "y": 400 },
      "properties": { "a": { "type": "number", "value": 0.05 } }
    },
    "node_normal": {
      "id": "node_normal", "type": "material.normal", "name": "Normal",
      "position": { "x": 100, "y": 520 }, "properties": {}
    },
    "node_viewdir": {
      "id": "node_viewdir", "type": "material.viewdir", "name": "View Direction",
      "position": { "x": 100, "y": 620 }, "properties": {}
    },
    "node_ndotv": {
      "id": "node_ndotv", "type": "math.dot", "name": "N dot V",
      "position": { "x": 320, "y": 570 }, "properties": {}
    },
    "node_abs": {
      "id": "node_abs", "type": "math.abs", "name": "Abs",
      "position": { "x": 480, "y": 570 }, "properties": {}
    },
    "node_one": {
      "id": "node_one", "type": "constants.scalar", "name": "One",
      "position": { "x": 480, "y": 680 },
      "properties": { "a": { "type": "number", "value": 1.0 } }
    },
    "node_one_minus": {
      "id": "node_one_minus", "type": "math.subtract", "name": "1 - |N.V|",
      "position": { "x": 660, "y": 620 }, "properties": {}
    },
    "node_falloff": {
      "id": "node_falloff", "type": "constants.scalar", "name": "Falloff Exp",
      "position": { "x": 660, "y": 740 },
      "properties": { "a": { "type": "number", "value": 4.0 } }
    },
    "node_fresnel": {
      "id": "node_fresnel", "type": "math.power", "name": "Power",
      "position": { "x": 840, "y": 680 }, "properties": {}
    },
    "node_rim_color": {
      "id": "node_rim_color", "type": "constants.color3", "name": "Rim",
      "position": { "x": 840, "y": 800 },
      "properties": {
        "r": { "type": "number", "value": 0.6 },
        "g": { "type": "number", "value": 0.8 },
        "b": { "type": "number", "value": 1.0 }
      }
    },
    "node_emissive": {
      "id": "node_emissive", "type": "math.multiply", "name": "Edge Glow",
      "position": { "x": 1040, "y": 740 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 1280, "y": 400 }, "properties": {}
    }
  },
  "edges": {
    "edge_base":   { "id": "edge_base",   "sourceNodeId": "node_basecolor",     "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_0" },
    "edge_metal":  { "id": "edge_metal",  "sourceNodeId": "node_metalness",     "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_1" },
    "edge_rough":  { "id": "edge_rough",  "sourceNodeId": "node_roughness",     "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_2" },
    "edge_n":      { "id": "edge_n",      "sourceNodeId": "node_normal",        "sourcePortId": "out_0", "targetNodeId": "node_ndotv",      "targetPortId": "in_0" },
    "edge_v":      { "id": "edge_v",      "sourceNodeId": "node_viewdir",       "sourcePortId": "out_0", "targetNodeId": "node_ndotv",      "targetPortId": "in_1" },
    "edge_abs":    { "id": "edge_abs",    "sourceNodeId": "node_ndotv",         "sourcePortId": "out_0", "targetNodeId": "node_abs",        "targetPortId": "in_0" },
    "edge_one":    { "id": "edge_one",    "sourceNodeId": "node_one",           "sourcePortId": "out_0", "targetNodeId": "node_one_minus",  "targetPortId": "in_0" },
    "edge_dot_in": { "id": "edge_dot_in", "sourceNodeId": "node_abs",           "sourcePortId": "out_0", "targetNodeId": "node_one_minus",  "targetPortId": "in_1" },
    "edge_pow_x":  { "id": "edge_pow_x",  "sourceNodeId": "node_one_minus",     "sourcePortId": "out_0", "targetNodeId": "node_fresnel",    "targetPortId": "in_0" },
    "edge_pow_e":  { "id": "edge_pow_e",  "sourceNodeId": "node_falloff",       "sourcePortId": "out_0", "targetNodeId": "node_fresnel",    "targetPortId": "in_1" },
    "edge_rim_c":  { "id": "edge_rim_c",  "sourceNodeId": "node_rim_color",     "sourcePortId": "out_0", "targetNodeId": "node_emissive",   "targetPortId": "in_0" },
    "edge_rim_f":  { "id": "edge_rim_f",  "sourceNodeId": "node_fresnel",       "sourcePortId": "out_0", "targetNodeId": "node_emissive",   "targetPortId": "in_1" },
    "edge_emit":   { "id": "edge_emit",   "sourceNodeId": "node_emissive",      "sourcePortId": "out_0", "targetNodeId": "node_output",     "targetPortId": "in_4" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- Roughness 0.05 produces near-mirror reflections — the strongest single visual cue for glass.
- Metalness 0.9 makes the material strongly reflect the environment's IBL contribution; combined with low roughness, the surface picks up sharp specular highlights.
- The fresnel emissive boost (same pattern as `shader-graph-fresnel-rim`) bright-edges silhouettes so the surface reads as semi-transparent even when it's actually opaque.
- A subtly blue base color (0.85/0.9/1.0) matches "clear glass" expectations without going full cyan.

ON ACTUAL TRANSPARENCY

If the user explicitly wants see-through:
1. Apply this graph to a material.
2. Tell them: "Enable alpha blending on the material's render mode in the Properties panel — that's an engine-side setting outside the shader graph."
3. Optionally compute an alpha value (e.g., a fresnel-driven `0.3..0.9` ramp) and consider exposing it as a parameter if the user wants to tune transparency.

Do not invent a node to express "transparent." There isn't one. The graph's `output.material_output` doesn't have an alpha port — that's intentional in the current PBR pipeline.

VARIATIONS
- **Tinted glass:** change `node_basecolor` and `node_rim_color` to a tint (e.g., green for absinthe glass).
- **Frosted glass:** raise `node_roughness` to 0.4–0.6. The surface becomes diffuse-looking; the fresnel rim still reads as glass-like.
- **Stronger edge:** raise `node_falloff.value` to 6–8 for a thinner, more pronounced rim.

CAVEATS
- This is opaque geometry rendered to look like glass. Objects _behind_ it will not be visible without engine blend state.
- High metalness depends on a meaningful environment map / IBL in the scene to look correct. In a featureless scene, the reflection won't sell the effect — check that the scene's lighting environment is set.
