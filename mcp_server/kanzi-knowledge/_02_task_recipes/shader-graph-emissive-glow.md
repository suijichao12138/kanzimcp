---
title: Recipe — emissive glow (pulsing or constant)
description: PBR shader graph that drives the emissive output with either a constant color or a time-modulated pulse. Drives output.material_output.in_4 (emissive vec3).
tags: [shader-graph, recipe, pbr, emissive, glow, pulse, time, animation]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, vec3_float, pbr, time, node_time, node_freq, node_phase, node_sin, node_pulse01, node_emissive, node_basecolor, node_half, node_scaled, x]
---
Emissive glow on a PBR material

Drive the emissive channel of `output.material_output` with a color, optionally modulated by `builtin.time` for a pulse. Works on any PBR-rendered surface — assign the resulting material to a mesh's `Node3D.Material`.

GRAPH TYPE: `pbr`

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

WORKED EXAMPLE — pulsing warm-orange glow

User: "Create a shader graph called WarmGlow that makes the material pulse with a warm orange light."

Two tool calls:

1. `create_shader_graph(name="WarmGlow")`.
2. `set_shader_graph_model(name="WarmGlow", model_json=<stringified JSON below>)`.

```json
{
  "id": "8a3b2c1e-4d56-4789-a012-3456789abcde",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "WarmGlow",
    "description": "Pulsing warm-orange emissive glow",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_basecolor": {
      "id": "node_basecolor", "type": "constants.color4", "name": "Base Color",
      "position": { "x": 100, "y": 200 },
      "properties": {
        "r": { "type": "number", "value": 0.2 },
        "g": { "type": "number", "value": 0.1 },
        "b": { "type": "number", "value": 0.05 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_metalness": {
      "id": "node_metalness", "type": "constants.scalar", "name": "Metallic",
      "position": { "x": 100, "y": 320 },
      "properties": { "a": { "type": "number", "value": 0.0 } }
    },
    "node_roughness": {
      "id": "node_roughness", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 100, "y": 400 },
      "properties": { "a": { "type": "number", "value": 0.6 } }
    },
    "node_emissive_color": {
      "id": "node_emissive_color", "type": "constants.color3", "name": "Glow Color",
      "position": { "x": 100, "y": 500 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 0.5 },
        "b": { "type": "number", "value": 0.15 }
      }
    },
    "node_time": {
      "id": "node_time", "type": "builtin.time", "name": "Time",
      "position": { "x": 100, "y": 620 }, "properties": {}
    },
    "node_freq": {
      "id": "node_freq", "type": "constants.scalar", "name": "Pulse Freq",
      "position": { "x": 100, "y": 720 },
      "properties": { "a": { "type": "number", "value": 2.0 } }
    },
    "node_phase": {
      "id": "node_phase", "type": "math.multiply", "name": "t * freq",
      "position": { "x": 300, "y": 670 }, "properties": {}
    },
    "node_sin": {
      "id": "node_sin", "type": "math.sin", "name": "Sin",
      "position": { "x": 480, "y": 670 }, "properties": {}
    },
    "node_half": {
      "id": "node_half", "type": "constants.scalar", "name": "Half",
      "position": { "x": 480, "y": 780 },
      "properties": { "a": { "type": "number", "value": 0.5 } }
    },
    "node_scaled": {
      "id": "node_scaled", "type": "math.multiply", "name": "Sin * 0.5",
      "position": { "x": 640, "y": 670 }, "properties": {}
    },
    "node_pulse01": {
      "id": "node_pulse01", "type": "math.add", "name": "0.5 + 0.5*Sin",
      "position": { "x": 800, "y": 670 }, "properties": {}
    },
    "node_emissive": {
      "id": "node_emissive", "type": "math.multiply", "name": "Glow * Pulse",
      "position": { "x": 980, "y": 560 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 1240, "y": 350 }, "properties": {}
    }
  },
  "edges": {
    "edge_base":     { "id": "edge_base",     "sourceNodeId": "node_basecolor",      "sourcePortId": "out_0", "targetNodeId": "node_output",   "targetPortId": "in_0" },
    "edge_metal":    { "id": "edge_metal",    "sourceNodeId": "node_metalness",      "sourcePortId": "out_0", "targetNodeId": "node_output",   "targetPortId": "in_1" },
    "edge_rough":    { "id": "edge_rough",    "sourceNodeId": "node_roughness",      "sourcePortId": "out_0", "targetNodeId": "node_output",   "targetPortId": "in_2" },
    "edge_tfreq":    { "id": "edge_tfreq",    "sourceNodeId": "node_time",           "sourcePortId": "out_0", "targetNodeId": "node_phase",    "targetPortId": "in_0" },
    "edge_freq":     { "id": "edge_freq",     "sourceNodeId": "node_freq",           "sourcePortId": "out_0", "targetNodeId": "node_phase",    "targetPortId": "in_1" },
    "edge_phase":    { "id": "edge_phase",    "sourceNodeId": "node_phase",          "sourcePortId": "out_0", "targetNodeId": "node_sin",      "targetPortId": "in_0" },
    "edge_scale_s":  { "id": "edge_scale_s",  "sourceNodeId": "node_sin",            "sourcePortId": "out_0", "targetNodeId": "node_scaled",   "targetPortId": "in_0" },
    "edge_scale_h":  { "id": "edge_scale_h",  "sourceNodeId": "node_half",           "sourcePortId": "out_0", "targetNodeId": "node_scaled",   "targetPortId": "in_1" },
    "edge_offset_h": { "id": "edge_offset_h", "sourceNodeId": "node_half",           "sourcePortId": "out_0", "targetNodeId": "node_pulse01",  "targetPortId": "in_0" },
    "edge_offset_s": { "id": "edge_offset_s", "sourceNodeId": "node_scaled",         "sourcePortId": "out_0", "targetNodeId": "node_pulse01",  "targetPortId": "in_1" },
    "edge_glow":     { "id": "edge_glow",     "sourceNodeId": "node_emissive_color", "sourcePortId": "out_0", "targetNodeId": "node_emissive", "targetPortId": "in_0" },
    "edge_pulse":    { "id": "edge_pulse",    "sourceNodeId": "node_pulse01",        "sourcePortId": "out_0", "targetNodeId": "node_emissive", "targetPortId": "in_1" },
    "edge_emit":     { "id": "edge_emit",     "sourceNodeId": "node_emissive",       "sourcePortId": "out_0", "targetNodeId": "node_output",   "targetPortId": "in_4" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- `builtin.time.out_0` is `x` (displayName "Seconds", float). The codegen reads it from the engine's `kzTime` fixed uniform — seconds since shader bind, advances each frame while Preview renders. Multiply by frequency to set pulse rate.
- `math.sin` of phase produces -1..1. The chain `0.5 + 0.5 * sin(t*freq)` collapses that to a single-frequency 0..1 pulse — **and crucially has value 0.5 at t=0**, so the emissive sits at half-brightness the moment Preview starts. With `abs(sin)` instead, the t=0 value is 0 and the surface renders pure black until t advances past the first quarter-period.
- `math.multiply` between a vec3 (`constants.color3.out_0`) and a float (`math.add.out_0`) resolves to the `vec3_float` variant — output is vec3.
- `output.material_output.in_4` is the emissive port (vec3). Connecting the modulated glow color here brightens the surface independently of lighting.

> **Why not `abs(sin)`?** It's one node cheaper but reads as **0 at t=0**, so the surface renders dead-black the first frame of Preview. `0.5 + 0.5 * sin` reads at half-brightness immediately. See `shader-graph-time-driven-effects-need-nonzero-t0` for the t=0 startup pattern.

PREVIEW PRECONDITION
Studio Preview must be playing for the pulse to animate — `builtin.time` is the engine's `kzTime` ticker, which advances per-frame while the scene renders. With Preview paused, the pulse sits at whatever `kzTime` was when the pause hit (typically 0 if Preview never ran). Mention this in the response if the user reports "no animation."

VARIATIONS
- **Constant glow:** drop `node_time`/`node_freq`/`node_phase`/`node_sin`/`node_half`/`node_scaled`/`node_pulse01`/`node_emissive`. Wire `node_emissive_color.out_0` directly to `node_output.in_4`.
- **Slower, smoother pulse:** lower `node_freq.value` (e.g., 0.5 for 0.5 Hz).
- **Glow + diffuse base:** brighter `node_basecolor` for a surface that's both lit and glowing.
- **Wider amplitude swing:** replace `node_half` (0.5) with a larger constant, e.g., 0.8 — pulse oscillates between 0.2 (always-on baseline) and 1.8 (HDR peak). Useful for stronger pulses where the surface should still glow at the trough.

CAVEATS
- Emissive contribution scales with engine HDR / tonemapping settings; in extreme cases a value > 1 in the color may visually saturate. Start with values in 0..1 and tune from there.
- Pulsing-emissive look ALSO works as a built-in material with a binding driving `Emissive` — see the `create_material` tool. Use shader-graph only when the pulse curve is non-trivial or composes with other graph effects.
- Scene needs at least one light source for the surface to render anything beyond emissive — base color alone in an unlit scene produces near-black.
