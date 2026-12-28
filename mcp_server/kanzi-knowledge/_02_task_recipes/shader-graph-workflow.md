---
title: Recipe — author or modify a Shader Graph
description: Read-mutate-write workflow for Shader Graph items via the JSON model. Includes a complete horizontal red-to-blue gradient example.
tags: [shader-graph, recipe, workflow, json, gradient, fullscreen]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [validation_failed, id, version, out_0, in_0, u, alpha, vec4_vec4_float, fullscreen, pbr]
---
Shader Graph authoring — workflow

The Shader Graph editor (WebView2 panel) round-trips a single JSON document with the host. You author or edit a graph by writing that JSON via `update_shader_graph`. The editor, if open on the same item, receives the new state immediately and re-renders.

WORKFLOW
1. **Discover.** `list_shader_graphs` to see what exists, or `search_entities` if the user pointed at one.
2. **(PBR graphs only) — pre-create and rename a PhysicallyBased MaterialType.** See PBR PREREQUISITE below. Skip for `fullscreen` graphs.
3. **Create or read.**
   - New graph: `create_shader_graph(name)`. The item exists but has no model yet.
   - Existing graph: `get_shader_graph_model(name)` to read the current JSON. Deserialize, mutate in memory.
4. **Write.** `set_shader_graph_model(name, model_json)` with the complete JSON. The host validates JSON well-formedness; schema-level errors come back as `validation_failed` with a parser message — fix and retry.
5. **Tell the user.** Briefly confirm what was written. If the editor isn't open on the graph, suggest the user open it from the Library panel to see the result. For PBR graphs, also remind them to open the graph in the editor so codegen overwrites the shader files.

PBR PREREQUISITE — create a matching MaterialType before the graph
A `pbr` shader graph **does not by itself produce a renderable material.** The editor's codegen writes GLSL files named after the graph (`<GraphName>.vert.glsl`, `<GraphName>.frag.glsl`), and those files only matter to the engine if there's a MaterialType with matching-name shader children pointing at them. Without this prerequisite, the graph appears authorable but produces nothing assignable to a mesh.

For a graph named `WarmGlow`, the chain is:

1. **Get-or-duplicate the MaterialType.** Two branches depending on whether `PhysicallyBased` already exists in the project:

    - **Branch A — fresh project (no existing PhysicallyBased MaterialType):**
        - `create_material(material_type_name="PhysicallyBased")` — creates MaterialType `PhysicallyBased`, Material instance `PhysicallyBasedMaterial`, shader files `PhysicallyBased.vert.glsl` / `PhysicallyBased.frag.glsl`.
        - `set_property(target_kind='resource', resource_name="PhysicallyBased", resource_type="material type", property_name="Name", value="WarmGlow")` — rename the MaterialType. Studio cascades the rename to the shader-file children.
        - The Material instance is named `PhysicallyBasedMaterial`.

    - **Branch B — project already has a PhysicallyBased MaterialType (common when PBR assets are imported):**
        - `create_material("PhysicallyBased")` will return "already exists" — do not retry.
        - Instead: `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="WarmGlow")`. **Always pass `new_name` explicitly** — without it, the duplicate gets a Studio auto-generated name (`PhysicallyBased_1`) and Studio's cascade still works, but you lose the predictability of the result. With `new_name="WarmGlow"`, the duplicated MaterialType is born with the right name.
        - The Material instance is created as `PhysicallyBased_1Material` (or `PhysicallyBased_<n>Material` if multiple duplicates exist). Studio does NOT auto-rename the Material instance to match the new MaterialType name.

2. **Rename the Material instance — REQUIRED, not optional.** The instance name determines what `set_property(target_kind='node', ...)` references when assigning to a mesh; if it's left as `PhysicallyBased_1Material`, the mesh assignment becomes obscure to the user and indistinguishable from arbitrary duplicates.

    - If you took Branch A: `set_property(target_kind='resource', resource_name="PhysicallyBasedMaterial", resource_type="material", property_name="Name", value="WarmGlowMaterial")`.
    - If you took Branch B: `set_property(target_kind='resource', resource_name="PhysicallyBased_1Material", resource_type="material", property_name="Name", value="WarmGlowMaterial")`. If the suffix isn't `_1`, list materials via `list_properties(target_kind='resource')` or check by elimination — the instance you want is the one created by the duplicate step.

3. `create_shader_graph(name="WarmGlow")`.
4. `set_shader_graph_model(name="WarmGlow", model_json=<...>)`.
5. Assign the material to the mesh: `set_property(target_kind='node', node="<selected mesh>", property_name="Mesh Material", value="WarmGlowMaterial")`.
6. Tell the user: "Open the WarmGlow graph in the editor — that triggers codegen which overwrites `WarmGlow.vert.glsl` / `WarmGlow.frag.glsl` with the graph-generated GLSL. The material on your mesh will pick up the new shaders. For time-driven effects, run Preview — `builtin.time` only ticks during active playback."

For `fullscreen` graphs this prerequisite **does not apply** — fullscreen graphs are post-FX render-pass targets and don't need a backing MaterialType in the Material Type Library.

> **About `"shader source file"` as a resource_type.** It exists in the `set_property(target_kind='resource', ...)` enum because shader source files are project resources, and there are legitimate reasons to set their properties directly (e.g., manually re-targeting an existing file to a renamed MaterialType in a one-off recovery scenario). For the standard PBR-shader-graph creation chain above, **you should not call it** — Studio's cascade already does the rename, and your call will fail because the source file no longer exists with its pre-cascade name. If you wrote tool calls assuming you need to rename the files manually, remove those calls.

WRITING DISCIPLINE (also in shader-graph-model-schema)
- Generate a fresh `id` (UUID) only for a brand-new graph; preserve the existing id when modifying.
- Update `metadata.lastModifiedAt` to now.
- Bump `version`.
- Use the dot-namespaced node IDs from shader-graph-node-types — invented types are silently ignored.
- Edges reference port IDs (`out_0`, `in_0`), not port names.
- Exactly one output node, matching `metadata.graphType` (`output.output` for fullscreen, `output.material_output` for pbr).

WORKED EXAMPLE — horizontal red-to-blue gradient (fullscreen)

User: "Create a shader graph named Gradient that fades horizontally from red on the left to blue on the right."

Two tool calls:

1. `create_shader_graph` with `name: "Gradient"`.
2. `update_shader_graph` with `shader_graph_name: "Gradient"` and `model` set to the JSON below (stringified before placing in the tool argument).

```json
{
  "id": "f4d2c8a6-1b34-4e7d-9f2e-c8a610b34e7d",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "fullscreen",
    "name": "Gradient",
    "description": "Horizontal red-to-blue gradient",
    "createdAt": "2026-05-21T12:00:00Z",
    "lastModifiedAt": "2026-05-21T12:00:00Z"
  },
  "nodes": {
    "node_uv": {
      "id": "node_uv", "type": "builtin.uv", "name": "UV",
      "position": { "x": 100, "y": 200 }, "properties": {}
    },
    "node_red": {
      "id": "node_red", "type": "constants.color4", "name": "Red",
      "position": { "x": 100, "y": 350 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 0.0 },
        "b": { "type": "number", "value": 0.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_blue": {
      "id": "node_blue", "type": "constants.color4", "name": "Blue",
      "position": { "x": 100, "y": 500 },
      "properties": {
        "r": { "type": "number", "value": 0.0 },
        "g": { "type": "number", "value": 0.0 },
        "b": { "type": "number", "value": 1.0 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_lerp": {
      "id": "node_lerp", "type": "math.lerp", "name": "Lerp",
      "position": { "x": 400, "y": 350 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.output", "name": "Output",
      "position": { "x": 700, "y": 350 }, "properties": {}
    }
  },
  "edges": {
    "edge_red":   { "id": "edge_red",   "sourceNodeId": "node_red",  "sourcePortId": "out_0", "targetNodeId": "node_lerp",   "targetPortId": "in_0" },
    "edge_blue":  { "id": "edge_blue",  "sourceNodeId": "node_blue", "sourcePortId": "out_0", "targetNodeId": "node_lerp",   "targetPortId": "in_1" },
    "edge_alpha": { "id": "edge_alpha", "sourceNodeId": "node_uv",   "sourcePortId": "out_1", "targetNodeId": "node_lerp",   "targetPortId": "in_2" },
    "edge_out":   { "id": "edge_out",   "sourceNodeId": "node_lerp", "sourcePortId": "out_0", "targetNodeId": "node_output", "targetPortId": "in_0" }
  },
  "parameters": {}
}
```

Why it renders:
- `builtin.uv.out_1` is the `u` channel (float 0→1 left to right) — fed into `math.lerp.in_2` (`alpha`).
- `math.lerp` with two vec4 inputs and a float alpha picks the `vec4_vec4_float` variant and returns vec4.
- `output.output.in_0` accepts vec4. No type-coercion plumbing needed.

ERROR-HANDLING NOTES
- If any shader-graph tool returns `validation_failed` with a message about the Shader Graph editor being an experimental feature, the user has the preference disabled. Relay the suggestion verbatim — they need to enable it in File → Preferences → Experimental → Shader Graph Editor before retrying. Do not attempt to call shader-graph tools again until the user confirms they have enabled it.
- If `update_shader_graph` returns `validation_failed`, the message echoes the JSON parser error (offset, expected token). Fix the JSON and retry — don't try to recover from random points in the document; rewrite the offending node or edge cleanly.
- If the editor canvas doesn't update after a successful write, the user likely doesn't have the Shader Graph editor open on that graph. Suggest opening it from the Library panel.
- Modifying an existing graph: always start with `list_shader_graphs` — overwriting blind erases the user's previous work.
