---
title: Error catalog — set_shader_graph_model / validate_shader_graph_model structured failures
description: The host validates shader-graph model JSON before persisting. Each violation comes back as a structured error with a code (MalformedJson, MissingRequiredField, InconsistentNodeId, DanglingEdgeEndpoint, UnknownParentId, UnknownParameterBinding, GraphContainsCycle, NoOutputNode, MultipleOutputNodes, OutputNodeMismatch) plus the offending node/edge/port id and a remediation hint. This entry maps each code to the typical authoring mistake and the fix.
tags: [error, shader-graph, validation, self-correction, structured-errors, set_shader_graph_model, validate_shader_graph_model]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, name, type, fullscreen, pbr, out_0, in_0, parentId, parameterBinding, graphType, schemaVersion, nodes, parameters, color, metalness, roughness, emissive, validation_failed]
---
Shader-graph validation error catalog

WHEN TO USE
You called `update_shader_graph` (action='set') or `update_shader_graph` (action='validate') and the response is `validation_failed` with one or more structured error entries. Each entry looks like:

```
[ErrorCode] Human-readable message (node='...', edge='...', port='...')
    Fix: remediation hint
```

This entry catalogs the codes the host emits and how to self-correct from each.

CHECKS THE HOST PERFORMS
The host runs structural and semantic validation against the model JSON before persisting. It does **not** validate against the node-type catalog (whether node-type IDs exist, whether port IDs match the resolved node, whether edge endpoints are type-correct) — those surface only on the editor compile pass after `update_shader_graph` (action='set') succeeds. So a clean `update_shader_graph` (action='validate') response does not guarantee the graph compiles in the editor.

ERROR CODES

`MalformedJson`
The JSON did not parse as a `ShaderGraphModel`. The message includes the parser's column/offset.
- Fix: re-emit the JSON. Common causes are unescaped quotes inside `glslCode` strings, trailing commas (System.Text.Json strict mode), and missing braces. The `update_shader_graph` (action='validate') dry-run will report this same code without writing.

`MissingRequiredField`
A required scalar was empty or absent. Common offenders: `node.type`, `node.id`, `edge.sourceNodeId` / `sourcePortId` / `targetNodeId` / `targetPortId`, `metadata.graphType`.
- Fix: re-emit the entity with the missing field populated. Check `shader-graph-model-schema` for the full required-field list per entity.

`InconsistentNodeId`
A node's `id` field did not match its key in the `nodes` dictionary. The dictionary key is canonical; the id field exists for symmetry with edges (which reference nodes by id, not by dictionary key).
- Fix: set `node.id = "<dictionary-key>"`, or move the entry under the key that matches the id.

`DanglingEdgeEndpoint`
An edge's `sourceNodeId` or `targetNodeId` referenced a node id that does not exist in the `nodes` dictionary. The error carries both the edge id and the missing node id.
- Fix: either add the missing node, change the edge endpoint to a node that exists, or remove the edge. Don't author placeholder edges expecting the editor to "wire them up later" — the catalog is closed and the editor will silently drop them on compile.

`UnknownParentId`
A node's `parentId` (used for group containment) pointed at a node id that doesn't exist.
- Fix: set `parentId` to an existing group-node id, or clear `parentId` to detach the node from any group.

`UnknownParameterBinding`
A node's `parameterBinding` (which exposes a node-property value as a shader uniform) referenced a parameter id that doesn't exist in the model's `parameters` dictionary.
- Fix: add the matching entry under `parameters`, or clear `parameterBinding`. See `shader-graph-model-schema` for the parameter entry shape.

`GraphContainsCycle`
The directed edge graph (source → target) contained a cycle. The error carries one node id from the cycle as a hook for tracing back. Shader graphs must be DAGs — the GLSL codegen unrolls upstream chains.
- Fix: remove an edge along the cycle. Common cause: copy-pasting a subgraph and forgetting to redirect feedback edges; also self-loops if you accidentally wired a node's output back into one of its own inputs.

`NoOutputNode`
The graph has no `output.output` or `output.material_output` node. A valid graph has exactly one output.
- Fix: add the appropriate output node. `output.output` for `graphType=fullscreen` (with a single vec4 `color` input); `output.material_output` for `graphType=pbr` (with `baseColor`, `metalness`, `roughness`, `emissive`, `ambientOcclusion` inputs). See `shader-graph-node-types` for the port table.

`MultipleOutputNodes`
The graph has more than one output node. The error carries the second (and any subsequent) output node id; the first is implicit.
- Fix: keep one output node and remove the extras. If you intentionally tried to "fork" to two outputs, that's not a supported pattern — re-author with a single output and combine upstream.

`OutputNodeMismatch`
The output node's type does not match `metadata.graphType`. Common offenders: `output.material_output` (a PBR node) in a `graphType=fullscreen` graph, or `output.output` (a fullscreen node) in a `graphType=pbr` graph.
- Fix: pick one side to change. Either flip `metadata.graphType` to match the output node's intent, or swap the output node type to match the declared `graphType`. PBR vs fullscreen is a meaningful UX distinction — don't pick arbitrarily; pick what the user actually wants.

CATALOG-LEVEL CHECKS NOT IN THIS LIST
The following are real failure modes but the host can't catch them (no host-side node-type catalog). They surface only after `update_shader_graph` (action='set') succeeds, when the editor recompiles the model:
- Unknown node-type IDs. The editor renders the node on the canvas but codegen produces a broken shader. See `shader-graph-math-ops-catalog-is-closed` and `shader-graph-no-light-direction-node` for the common cases.
- Unknown port IDs. The edge dangles silently in codegen.
- Type-mismatched edges (e.g., wiring a vec3 into a vec4 port without a `builtin.combine4`). May compile to broken GLSL, may not.

Use `update_shader_graph` (action='validate') for the host-side dry-run before paying the side effect, then assume the editor compile pass will surface any catalog-level mismatch on the next round-trip.
