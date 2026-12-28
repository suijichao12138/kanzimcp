---
title: Shader Graph model schema
description: JSON schema for the ShaderGraphModel document exchanged with the Kanzi Shader Graph editor — fields, node and edge shape, parameter promotion, port-id convention.
tags: [shader-graph, schema, json, nodes, edges, parameters]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, inputs, outputs, parameters, out_0, in_0, in_1, in_2, result, a, b, alpha, fullscreen, pbr]
---
ShaderGraphModel — JSON schema

The Shader Graph editor (Kanzi Studio's WebView2 panel) round-trips a single JSON document with the host. `list_shader_graphs` returns this JSON; `update_shader_graph` writes it. Field names are camelCase.

TOP-LEVEL SHAPE
```
{
  "id": "uuid-string",                     // unique per model, regenerate when cloning
  "version": 1,                            // int; bump on each write you author
  "metadata": { ... },
  "nodes":      { "<nodeId>": <NodeDef>, ... },   // dict, keyed by node id
  "edges":      { "<edgeId>": <EdgeDef>, ... },   // dict, keyed by edge id
  "parameters": { "<paramId>": <ParamDef>, ... }, // dict, may be empty
  "nodeCompilationResults": { ... }        // optional, host-owned; omit when writing
}
```

METADATA
```
{
  "schemaVersion": "2.1.0",
  "graphType":     "fullscreen" | "pbr",   // pipeline. fullscreen = post-FX, pbr = material. (An `unlit` enum value exists in the editor's code but its codegen path is not wired today — don't use it.)
  "name":          "string",
  "description":   "string",
  "createdAt":     "2026-05-21T12:34:56Z", // ISO-8601
  "lastModifiedAt": "2026-05-21T12:34:56Z"
}
```

NODE DEFINITION
```
{
  "id":       "node_1",                    // unique within graph; suggested form "node_<n>"
  "type":     "math.lerp",                 // dot-namespaced — see shader-graph-node-types
  "name":     "Lerp",                      // display label
  "position": { "x": 300, "y": 200 },      // canvas coordinates; ~200-300 px spacing reads cleanly
  "properties": {                          // node-type-specific; see node-types entry
    "<propName>": { "type": "<propType>", "value": <propValue> }
  },
  "parameterBinding": "param_1",           // optional — points at a parameters entry id
  "parentId":  "node_5",                   // optional — id of a group node containing this one
  "groupData": { ... },                    // visual-only payload for group nodes
  "noteData":  { ... }                     // visual-only payload for note nodes
}
```

EDGE DEFINITION
```
{
  "id":           "edge_1",
  "sourceNodeId": "node_1",
  "sourcePortId": "out_0",                 // output port id on the source node
  "targetNodeId": "node_2",
  "targetPortId": "in_0"                   // input port id on the target node
}
```

PORT-ID CONVENTION
Every node has an `inputs`/`outputs` schema (see shader-graph-node-types). Each port has an `id` (`out_0`, `in_0`, `in_1`, ...) and a `name` (`result`, `a`, `b`, `alpha`, ...). Edges reference **port ids**, not names. Names are display-only.

Example: `math.lerp` has inputs `in_0` (`a`), `in_1` (`b`), `in_2` (`alpha`), and one output `out_0` (`result`).

PARAMETER DEFINITION (optional — for user-tweakable values)
```
{
  "id":          "param_1",
  "name":        "Intensity",              // identifier
  "displayName": "Intensity",              // Properties-panel label
  "type":        "float",                  // float|vec2|vec3|vec4|color3|color4|int|texture
  "defaultValue": [0.5],                   // array, length matches type
  "nodeTypeId":  "constants.scalar",       // the constant node type this parameter materializes as
  "uniformName": "u_intensity",            // optional, GLSL identifier the codegen emits
  "group":       "Surface",                // optional Properties-panel grouping
  "order":       1                         // optional UI order
}
```

To promote a constant to a parameter: add the parameter to `parameters`, then set `parameterBinding` on the constant node to the parameter's id. The constant node's `properties.<value>` should match the parameter's `defaultValue`.

WRITING DISCIPLINE
- Regenerate `metadata.lastModifiedAt` on every write.
- Keep `id` stable across edits (don't generate a new UUID for the same logical graph).
- Bump `version` (informational; the host doesn't enforce a sequence).
- Omit `nodeCompilationResults` when authoring — the host fills it from the editor.
- Use the same port ids the node's schema declares; edges with stale `sourcePortId`/`targetPortId` are silently dropped by the editor on load.

DEFAULT GRAPH (what `create_shader_graph` + open-editor produces, for reference)
```
{
  "id": "<uuid>",
  "version": 0,
  "metadata": { "schemaVersion": "2.1.0", "graphType": "fullscreen", ... },
  "nodes": {
    "node_1": { "id": "node_1", "type": "output.material_output", "name": "Material Output",
                "position": { "x": 500, "y": 200 }, "properties": {} }
  },
  "edges": {},
  "parameters": {}
}
```

**Note on the default's quirk:** the editor's bootstrap default uses `graphType: "fullscreen"` *and* `output.material_output` together — internally inconsistent. The user is expected to fix one of the two on first edit. When you write a model from scratch via `update_shader_graph`, do not copy this combination: use `output.output` for `fullscreen` graphs and `output.material_output` for `pbr` graphs.
