---
title: Recipe — procedural stripes (fullscreen)
description: Fullscreen shader graph producing alternating-colour stripes from a UV coordinate using sin + clamp as a step-function approximation. Variant note for checker pattern.
tags: [shader-graph, recipe, fullscreen, procedural, stripes, pattern, checker, math]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, out_1, in_0, in_1, in_2, vec4_float, fullscreen, floor, fract, u, v, node_dark, node_bright, node_sharpen, node_freq, step_v]
---
Procedural stripes in a fullscreen graph

Generate alternating-colour stripes from `builtin.uv` using a sin-and-clamp trick. The catalog has no `step`/`floor`/`fract` ops, so a hard-edged 0/1 step is approximated by clamping a sharpened sine.

GRAPH TYPE: `fullscreen`

WORKED EXAMPLE — 10 vertical black/white stripes

User: "Create a shader graph called Stripes with vertical black and white bars."

Two tool calls:

1. `create_shader_graph(name="Stripes")`.
2. `set_shader_graph_model(name="Stripes", model_json=<stringified JSON below>)`.

```json
{
  "id": "d0e3f6a7-8b9c-4345-bcdf-0123456789ab",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "fullscreen",
    "name": "Stripes",
    "description": "Procedural vertical stripes",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_uv": {
      "id": "node_uv", "type": "builtin.uv", "name": "UV",
      "position": { "x": 100, "y": 250 }, "properties": {}
    },
    "node_freq": {
      "id": "node_freq", "type": "constants.scalar", "name": "Stripe Freq",
      "position": { "x": 100, "y": 380 },
      "properties": { "a": { "type": "number", "value": 31.4 } }
    },
    "node_phase": {
      "id": "node_phase", "type": "math.multiply", "name": "u * freq",
      "position": { "x": 320, "y": 320 }, "properties": {}
    },
    "node_sin": {
      "id": "node_sin", "type": "math.sin", "name": "Sin",
      "position": { "x": 500, "y": 320 }, "properties": {}
    },
    "node_sharpen": {
      "id": "node_sharpen", "type": "constants.scalar", "name": "Sharpen",
      "position": { "x": 500, "y": 440 },
      "properties": { "a": { "type": "number", "value": 100.0 } }
    },
    "node_amp": {
      "id": "node_amp", "type": "math.multiply", "name": "Amplify",
      "position": { "x": 680, "y": 380 }, "properties": {}
    },
    "node_zero": {
      "id": "node_zero", "type": "constants.scalar", "name": "Zero",
      "position": { "x": 680, "y": 510 },
      "properties": { "a": { "type": "number", "value": 0.0 } }
    },
    "node_one": {
      "id": "node_one", "type": "constants.scalar", "name": "One",
      "position": { "x": 680, "y": 580 },
      "properties": { "a": { "type": "number", "value": 1.0 } }
    },
    "node_step": {
      "id": "node_step", "type": "math.clamp", "name": "Step (clamp 0..1)",
      "position": { "x": 880, "y": 440 }, "properties": {}
    },
    "node_dark": {
      "id": "node_dark", "type": "constants.color4", "name": "Stripe A",
      "position": { "x": 880, "y": 580 },
      "properties": {
        "r": { "type": "number", "value": 0.0 },
        "g": { "type": "number", "value": 0.0 },
        "b": { "type": "number", "value": 0.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_bright": {
      "id": "node_bright", "type": "constants.color4", "name": "Stripe B",
      "position": { "x": 880, "y": 700 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 1.0 },
        "b": { "type": "number", "value": 1.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_lerp": {
      "id": "node_lerp", "type": "math.lerp", "name": "Lerp",
      "position": { "x": 1100, "y": 580 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.output", "name": "Output",
      "position": { "x": 1320, "y": 500 }, "properties": {}
    }
  },
  "edges": {
    "edge_u":      { "id": "edge_u",      "sourceNodeId": "node_uv",      "sourcePortId": "out_1", "targetNodeId": "node_phase",  "targetPortId": "in_0" },
    "edge_freq":   { "id": "edge_freq",   "sourceNodeId": "node_freq",    "sourcePortId": "out_0", "targetNodeId": "node_phase",  "targetPortId": "in_1" },
    "edge_sin":    { "id": "edge_sin",    "sourceNodeId": "node_phase",   "sourcePortId": "out_0", "targetNodeId": "node_sin",    "targetPortId": "in_0" },
    "edge_amp_a":  { "id": "edge_amp_a",  "sourceNodeId": "node_sin",     "sourcePortId": "out_0", "targetNodeId": "node_amp",    "targetPortId": "in_0" },
    "edge_amp_b":  { "id": "edge_amp_b",  "sourceNodeId": "node_sharpen", "sourcePortId": "out_0", "targetNodeId": "node_amp",    "targetPortId": "in_1" },
    "edge_clamp":  { "id": "edge_clamp",  "sourceNodeId": "node_amp",     "sourcePortId": "out_0", "targetNodeId": "node_step",   "targetPortId": "in_0" },
    "edge_min":    { "id": "edge_min",    "sourceNodeId": "node_zero",    "sourcePortId": "out_0", "targetNodeId": "node_step",   "targetPortId": "in_1" },
    "edge_max":    { "id": "edge_max",    "sourceNodeId": "node_one",     "sourcePortId": "out_0", "targetNodeId": "node_step",   "targetPortId": "in_2" },
    "edge_lerp_a": { "id": "edge_lerp_a", "sourceNodeId": "node_dark",    "sourcePortId": "out_0", "targetNodeId": "node_lerp",   "targetPortId": "in_0" },
    "edge_lerp_b": { "id": "edge_lerp_b", "sourceNodeId": "node_bright",  "sourcePortId": "out_0", "targetNodeId": "node_lerp",   "targetPortId": "in_1" },
    "edge_lerp_t": { "id": "edge_lerp_t", "sourceNodeId": "node_step",    "sourcePortId": "out_0", "targetNodeId": "node_lerp",   "targetPortId": "in_2" },
    "edge_out":    { "id": "edge_out",    "sourceNodeId": "node_lerp",    "sourcePortId": "out_0", "targetNodeId": "node_output", "targetPortId": "in_0" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- `builtin.uv.out_1` is `u` (float 0..1 left-to-right).
- Multiply by `31.4` ≈ 10π — **five full sine cycles** (ten half-cycles) across the surface — yields **10 stripes total: 5 dark + 5 bright** (one half-cycle each). The rule is `freq = N * π` for N stripes, since each stripe is a half-cycle and a half-cycle spans π in phase.
- `math.sin` produces -1..1; multiplying by `100` then clamping to `[0,1]` collapses to a near-step: positive→1, negative→0, with a hairline transition.
- `math.lerp(stripe_a, stripe_b, step)` selects between two `constants.color4` values per pixel.

VARIATIONS
- **Horizontal stripes:** drive from `builtin.uv.out_2` (`v`) instead of `out_1` (`u`).
- **Number of stripes:** `node_freq.value = N * π`. For 5 stripes: `5 * 3.14159 ≈ 15.7`.
- **Soft-edged stripes:** lower `node_sharpen.value` (e.g., 5) — the clamp output becomes a smooth ramp instead of a hard step.
- **Stripe colours:** edit `node_dark` / `node_bright` properties.
- **Checker pattern:** repeat the stripe chain for `v`, then combine with XOR. The cheapest 1-bit XOR on two 0/1 floats is `abs(step_u - step_v)`:
    - Build a second sin-clamp chain from `builtin.uv.out_2` → `step_v`.
    - `math.subtract(step_u, step_v)` → `math.abs` → use as the lerp alpha.

CAVEATS
- The sin-and-clamp trick isn't a true step — at the transition pixel the value is non-binary. Not visible on screen at any reasonable resolution; flag if a downstream node treats the output as a strict boolean.
- For very high frequencies (`freq > 200`), texture-resolution moiré can appear at oblique camera angles. Lower the frequency or add MSAA.
