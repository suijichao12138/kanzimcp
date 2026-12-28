---
title: Recipe — UV scroll on a texture
description: PBR shader graph that scrolls a sampled texture across the surface over time. Animates a Kanzi texture asset via UV + time math, drives baseColor.
tags: [shader-graph, recipe, pbr, texture, uv, scroll, animation, time]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, vec2_float, pbr, repeat, linear, textureResource, textureSlot, wrapMode, filterMode]
---
Scrolling-texture PBR material

Sample a Kanzi texture asset, offset its UVs over time, drive the result into baseColor. Useful for animated water, scrolling clouds, energy panels, conveyor belts.

GRAPH TYPE: `pbr`

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

PREREQUISITES
- A Kanzi texture resource exists in the project. If the user references "the texture I just imported," check the current selection (`search_entities`) or ask the user to paste the resource path — the plugin does not currently expose a generic resource-listing tool.
- The texture's `textureResource` property in `texture.texture` is set _after_ creation through the editor or a property setter — the graph JSON below leaves it as `null`, since the recipe is texture-agnostic.

WORKED EXAMPLE — horizontal scroll at 0.1 units/sec

User: "Create a shader graph called ScrollingPanel that scrolls a texture horizontally."

Two tool calls:

1. `create_shader_graph(name="ScrollingPanel")`.
2. `set_shader_graph_model(name="ScrollingPanel", model_json=<stringified JSON below>)`.

```json
{
  "id": "c9d2e5f6-7a8b-4234-acde-f01234567890",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "ScrollingPanel",
    "description": "Horizontally scrolling texture on baseColor",
    "createdAt": "2026-05-22T12:00:00Z",
    "lastModifiedAt": "2026-05-22T12:00:00Z"
  },
  "nodes": {
    "node_uv": {
      "id": "node_uv", "type": "builtin.uv", "name": "UV",
      "position": { "x": 100, "y": 200 }, "properties": {}
    },
    "node_time": {
      "id": "node_time", "type": "builtin.time", "name": "Time",
      "position": { "x": 100, "y": 340 }, "properties": {}
    },
    "node_speed": {
      "id": "node_speed", "type": "constants.vec2", "name": "Scroll Speed",
      "position": { "x": 100, "y": 440 },
      "properties": {
        "a": { "type": "number", "value": 0.1 },
        "b": { "type": "number", "value": 0.0 }
      }
    },
    "node_offset": {
      "id": "node_offset", "type": "math.multiply", "name": "time * speed",
      "position": { "x": 320, "y": 390 }, "properties": {}
    },
    "node_scrolled_uv": {
      "id": "node_scrolled_uv", "type": "math.add", "name": "UV + offset",
      "position": { "x": 520, "y": 290 }, "properties": {}
    },
    "node_texture": {
      "id": "node_texture", "type": "texture.texture", "name": "Albedo",
      "position": { "x": 740, "y": 290 },
      "properties": {
        "textureResource": { "type": "resource", "value": null, "resourceType": "texture" },
        "textureSlot": { "type": "enum", "value": "0" },
        "wrapMode": { "type": "enum", "value": "repeat" },
        "filterMode": { "type": "enum", "value": "linear" }
      }
    },
    "node_metalness": {
      "id": "node_metalness", "type": "constants.scalar", "name": "Metallic",
      "position": { "x": 740, "y": 480 },
      "properties": { "a": { "type": "number", "value": 0.0 } }
    },
    "node_roughness": {
      "id": "node_roughness", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 740, "y": 560 },
      "properties": { "a": { "type": "number", "value": 0.7 } }
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 1020, "y": 350 }, "properties": {}
    }
  },
  "edges": {
    "edge_t_speed":   { "id": "edge_t_speed",   "sourceNodeId": "node_time",         "sourcePortId": "out_0", "targetNodeId": "node_offset",       "targetPortId": "in_0" },
    "edge_speed":     { "id": "edge_speed",     "sourceNodeId": "node_speed",        "sourcePortId": "out_0", "targetNodeId": "node_offset",       "targetPortId": "in_1" },
    "edge_uv":        { "id": "edge_uv",        "sourceNodeId": "node_uv",           "sourcePortId": "out_0", "targetNodeId": "node_scrolled_uv",  "targetPortId": "in_0" },
    "edge_offset":    { "id": "edge_offset",    "sourceNodeId": "node_offset",       "sourcePortId": "out_0", "targetNodeId": "node_scrolled_uv",  "targetPortId": "in_1" },
    "edge_tex_uv":    { "id": "edge_tex_uv",    "sourceNodeId": "node_scrolled_uv",  "sourcePortId": "out_0", "targetNodeId": "node_texture",      "targetPortId": "in_0" },
    "edge_base":      { "id": "edge_base",      "sourceNodeId": "node_texture",      "sourcePortId": "out_0", "targetNodeId": "node_output",       "targetPortId": "in_0" },
    "edge_metal":     { "id": "edge_metal",     "sourceNodeId": "node_metalness",    "sourcePortId": "out_0", "targetNodeId": "node_output",       "targetPortId": "in_1" },
    "edge_rough":     { "id": "edge_rough",     "sourceNodeId": "node_roughness",    "sourcePortId": "out_0", "targetNodeId": "node_output",       "targetPortId": "in_2" }
  },
  "parameters": {}
}
```

WHY IT WORKS
- `builtin.time.out_0` is float seconds. `constants.vec2(speed_x, speed_y)` defines per-axis scroll rate.
- `math.multiply(time, speed_vec2)` resolves to the `vec2_float` variant — output is vec2.
- `math.add(uv, offset)` is vec2+vec2; the result feeds `texture.texture.in_0`.
- `texture.texture` with `wrapMode: "repeat"` tiles the texture; UVs >1.0 wrap back to 0.
- The texture's vec4 output goes directly into `output.material_output.in_0` (baseColor accepts vec4).

ASSIGNING THE TEXTURE
The graph JSON above leaves `textureResource.value` as `null`. After `update_shader_graph` succeeds, either:
1. Tell the user to open the graph editor, click the Texture node, and pick the asset in the Properties panel; or
2. If the user named a specific texture resource, write the resource reference into the node's `textureResource.value` (use `list_shader_graphs` to read, mutate the value, write back with `update_shader_graph`).

VARIATIONS
- **Diagonal scroll:** non-zero values in both `node_speed.a` and `node_speed.b`.
- **Tiling + scroll:** insert `builtin.tilingoffset(uv, tiling_vec2, offset_vec2)` before `math.add` to tile the texture multiple times across the surface.
- **Sample with custom UVs (e.g., world-position-projected):** swap `builtin.uv` for a math chain that builds the sample coordinate.

CAVEATS
- `textureSlot` 0–3 selects which engine texture slot the sampler reads from. The default slot 0 is usually the right answer; only set non-zero when explicitly composing with other shaders or render passes that reserve slots.
- For non-tiling textures, set `wrapMode: "clamp"` — otherwise UVs > 1.0 sample the edge pixel repeatedly across the surface.
- **Preview must be running for the scroll to animate.** `builtin.time` reads the engine's `kzTime` fixed uniform, which advances per-frame while Preview renders. At t=0 the scroll offset is (0, 0), which is the correct default starting position — the texture begins scrolling as t advances. With Preview paused, the texture sits at whatever offset `kzTime` was when the pause hit. If the user reports "no scrolling," confirm Preview is playing. See `shader-graph-time-driven-effects-need-nonzero-t0` for the t=0 startup pattern.
