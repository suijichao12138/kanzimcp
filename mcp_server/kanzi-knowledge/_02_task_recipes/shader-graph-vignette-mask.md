---
title: Recipe — vignette mask (fullscreen)
description: Fullscreen shader graph producing a radial brightness mask — bright at center, dark at edges. Standalone mask, not a composite over rendered scene (which belongs to render passes).
tags: [shader-graph, recipe, fullscreen, vignette, mask, radial, gradient]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, fullscreen, node_bright, node_center, node_falloff]
---
Vignette mask in a fullscreen graph

A radial brightness mask: bright at the center, falling off to dark at the corners. Useful as a standalone effect or as a building block for compositing.

> **Caveat — read first.** This is a _vignette mask_, not a _vignette over your scene_. A fullscreen shader graph has no scene-color input — `output.output` _writes_ the final color, it doesn't _receive_ the rendered scene. If the user wants a vignette that darkens an existing render, the right tool is a render pass that takes the scene buffer as an input and multiplies by a vignette mask. Tell the user this. See `shader-graph-authoring-limits`.

GRAPH TYPE: `fullscreen`

WORKED EXAMPLE — black-edged vignette mask

User: "Create a vignette shader graph called Vignette."

Two tool calls:

1. `create_shader_graph(name="Vignette")`.
2. `set_shader_graph_model(name="Vignette", model_json=<stringified JSON below>)`.

```json
{
  "id": "f2a5b8c9-0dbe-4567-defa-23456789abcd",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "fullscreen",
    "name": "Vignette",
    "description": "Radial brightness mask (standalone, not over scene)",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_uv": {
      "id": "node_uv", "type": "builtin.uv", "name": "UV",
      "position": { "x": 100, "y": 250 }, "properties": {}
    },
    "node_center": {
      "id": "node_center", "type": "constants.vec2", "name": "Center",
      "position": { "x": 100, "y": 380 },
      "properties": {
        "a": { "type": "number", "value": 0.5 },
        "b": { "type": "number", "value": 0.5 }
      }
    },
    "node_offset": {
      "id": "node_offset", "type": "math.subtract", "name": "UV - Center",
      "position": { "x": 320, "y": 320 }, "properties": {}
    },
    "node_dist": {
      "id": "node_dist", "type": "math.length", "name": "Distance",
      "position": { "x": 500, "y": 320 }, "properties": {}
    },
    "node_zero": {
      "id": "node_zero", "type": "constants.scalar", "name": "Zero",
      "position": { "x": 500, "y": 460 },
      "properties": { "a": { "type": "number", "value": 0.0 } }
    },
    "node_one": {
      "id": "node_one", "type": "constants.scalar", "name": "One",
      "position": { "x": 500, "y": 530 },
      "properties": { "a": { "type": "number", "value": 1.0 } }
    },
    "node_dist01": {
      "id": "node_dist01", "type": "math.clamp", "name": "Clamp 0..1",
      "position": { "x": 700, "y": 380 }, "properties": {}
    },
    "node_inv": {
      "id": "node_inv", "type": "math.subtract", "name": "1 - dist",
      "position": { "x": 900, "y": 380 }, "properties": {}
    },
    "node_falloff": {
      "id": "node_falloff", "type": "constants.scalar", "name": "Falloff Exp",
      "position": { "x": 900, "y": 540 },
      "properties": { "a": { "type": "number", "value": 1.5 } }
    },
    "node_mask": {
      "id": "node_mask", "type": "math.power", "name": "Power",
      "position": { "x": 1100, "y": 460 }, "properties": {}
    },
    "node_dark": {
      "id": "node_dark", "type": "constants.color4", "name": "Edge",
      "position": { "x": 1100, "y": 600 },
      "properties": {
        "r": { "type": "number", "value": 0.0 },
        "g": { "type": "number", "value": 0.0 },
        "b": { "type": "number", "value": 0.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_bright": {
      "id": "node_bright", "type": "constants.color4", "name": "Center",
      "position": { "x": 1100, "y": 720 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 1.0 },
        "b": { "type": "number", "value": 1.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_lerp": {
      "id": "node_lerp", "type": "math.lerp", "name": "Lerp",
      "position": { "x": 1320, "y": 600 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.output", "name": "Output",
      "position": { "x": 1540, "y": 500 }, "properties": {}
    }
  },
  "edges": {
    "edge_uv":     { "id": "edge_uv",     "sourceNodeId": "node_uv",      "sourcePortId": "out_0", "targetNodeId": "node_offset",  "targetPortId": "in_0" },
    "edge_center": { "id": "edge_center", "sourceNodeId": "node_center",  "sourcePortId": "out_0", "targetNodeId": "node_offset",  "targetPortId": "in_1" },
    "edge_len":    { "id": "edge_len",    "sourceNodeId": "node_offset",  "sourcePortId": "out_0", "targetNodeId": "node_dist",    "targetPortId": "in_0" },
    "edge_clamp":  { "id": "edge_clamp",  "sourceNodeId": "node_dist",    "sourcePortId": "out_0", "targetNodeId": "node_dist01",  "targetPortId": "in_0" },
    "edge_cmin":   { "id": "edge_cmin",   "sourceNodeId": "node_zero",    "sourcePortId": "out_0", "targetNodeId": "node_dist01",  "targetPortId": "in_1" },
    "edge_cmax":   { "id": "edge_cmax",   "sourceNodeId": "node_one",     "sourcePortId": "out_0", "targetNodeId": "node_dist01",  "targetPortId": "in_2" },
    "edge_inv_a":  { "id": "edge_inv_a",  "sourceNodeId": "node_one",     "sourcePortId": "out_0", "targetNodeId": "node_inv",     "targetPortId": "in_0" },
    "edge_inv_b":  { "id": "edge_inv_b",  "sourceNodeId": "node_dist01",  "sourcePortId": "out_0", "targetNodeId": "node_inv",     "targetPortId": "in_1" },
    "edge_pow_x":  { "id": "edge_pow_x",  "sourceNodeId": "node_inv",     "sourcePortId": "out_0", "targetNodeId": "node_mask",    "targetPortId": "in_0" },
    "edge_pow_e":  { "id": "edge_pow_e",  "sourceNodeId": "node_falloff", "sourcePortId": "out_0", "targetNodeId": "node_mask",    "targetPortId": "in_1" },
    "edge_la":     { "id": "edge_la",     "sourceNodeId": "node_dark",    "sourcePortId": "out_0", "targetNodeId": "node_lerp",    "targetPortId": "in_0" },
    "edge_lb":     { "id": "edge_lb",     "sourceNodeId": "node_bright",  "sourcePortId": "out_0", "targetNodeId": "node_lerp",    "targetPortId": "in_1" },
    "edge_lt":     { "id": "edge_lt",     "sourceNodeId": "node_mask",    "sourcePortId": "out_0", "targetNodeId": "node_lerp",    "targetPortId": "in_2" },
    "edge_out":    { "id": "edge_out",    "sourceNodeId": "node_lerp",    "sourcePortId": "out_0", "targetNodeId": "node_output",  "targetPortId": "in_0" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- `builtin.uv.out_0` is the vec2 UV (0..1 across each axis).
- Subtracting `(0.5, 0.5)` re-centers it: distance from origin now equals distance from screen center.
- `math.length` of the offset produces a float distance (0 at center, up to ~0.71 at corners — sqrt(0.5²+0.5²)).
- `math.clamp` to 0..1 keeps the distance bounded (over-sized canvases or different aspect ratios could otherwise overflow). Then `1 - dist` inverts so center is bright.
- `math.power` reshapes the falloff curve. Exponent > 1 pushes the bright area toward center; exponent < 1 widens the bright area.
- `math.lerp(dark_color, bright_color, mask)` maps the mask float to a vec4 the output expects.

VARIATIONS
- **Coloured vignette:** change `node_bright` from white to a tint (cinematic warm-white: 1.0, 0.95, 0.85).
- **Off-center:** change `node_center` (e.g., `(0.5, 0.7)` for a top-biased vignette).
- **Harder edge:** raise `node_falloff.value` to 3–5 — the dark ring tightens.
- **Softer fade:** lower `node_falloff.value` to 0.5–1.0.

CAVEATS
- Standalone mask only. Cannot darken existing scene content from inside a fullscreen graph — the graph has no read access to the prior render. Compositing a vignette over a rendered scene is a render-pass task.
- The fullscreen graph fills its render target with the computed color. If the user expects "everything goes dark at the edges" while still seeing the scene, this is the wrong tool — redirect to render passes.
