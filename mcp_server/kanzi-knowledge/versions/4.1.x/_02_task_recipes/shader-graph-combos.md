---
title: Recipe — composing shader-graph tools with other AI Assistant tools
description: Studio-context workflows that combine the shader-graph tools (list/create/get/set) with the rest of the AI Assistant surface — resource lookup, graph duplication, mesh assignment.
tags: [shader-graph, recipe, workflow, combo, texture, resource, duplicate, assign, material]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, pbr, fullscreen, textureResource, textureSlot, validation_failed]
---
Shader-graph composition recipes

Three workflows that chain shader-graph tools with the rest of the AI Assistant tool surface. Each is one task spanning multiple tool calls — show the chain plainly in the response so the user can see what's happening.

## A — Use an imported texture as the albedo input

User: "Use the texture I just imported as the albedo for the ScrollingPanel graph."

CHAIN
1. If the user has the texture selected in the Library, `search_entities` returns its resource info. Otherwise, ask the user to paste the texture's exact resource path or name — the plugin does not currently expose a generic resource-listing tool.
2. `get_shader_graph_model(name="ScrollingPanel")` — read the current JSON. Deserialize, find the `texture.texture` node (the one feeding `output.material_output.in_0`).
3. Mutate the node's `properties.textureResource.value` to the resource path/id from step 1.
4. `set_shader_graph_model(name="ScrollingPanel", model_json=<modified JSON>)` — write back.
5. Confirm to the user: "Wired `<texture name>` to the Albedo node in ScrollingPanel."

JSON SHAPE — the property value to set
```json
"properties": {
  "textureResource": {
    "type": "resource",
    "value": "<resource path or id>",
    "resourceType": "texture"
  },
  "textureSlot": { "type": "enum", "value": "0" },
  "wrapMode": { "type": "enum", "value": "repeat" },
  "filterMode": { "type": "enum", "value": "linear" }
}
```

PITFALLS
- The graph may have **multiple** `texture.texture` nodes (e.g., one for albedo, one for normal map). Identify the right one by following edges to the output: the node whose output reaches `output.material_output.in_0` is the albedo input. Don't blindly write the first match.
- If the user named a resource that doesn't exist, surface that error plainly — don't fabricate a path. The write will succeed at the JSON level but the texture node will sample a missing resource.
- Setting `textureResource.value` to a string path works for project resources; for asset-library textures the convention is different. When unsure, ask the user to confirm the exact resource identifier.

## B — Duplicate a graph and tint it red

User: "Duplicate the Gradient graph as RedGradient and shift it warmer."

CHAIN
1. `get_shader_graph_model(name="Gradient")` — read the source JSON.
2. Generate a fresh `id` (new UUID) and update `metadata.name` to "RedGradient", `metadata.description` accordingly, `metadata.lastModifiedAt` to now.
3. Mutate node properties: find the `constants.color3` / `constants.color4` nodes (or `math.lerp` endpoints) and shift them toward warmer colors. For the red→blue gradient, change the "blue" endpoint to a warm-pink or red-orange so the gradient is red-to-warmer instead of red-to-blue.
4. `create_shader_graph(name="RedGradient")` — create the destination item.
5. `set_shader_graph_model(name="RedGradient", model_json=<modified JSON>)` — write the modified model.
6. Confirm to the user: "Duplicated Gradient as RedGradient with warmer endpoint."

PITFALLS
- **Don't preserve the source `id`.** Two graphs sharing a model id is invalid — generate a new UUID. (The plugin's `create_shader_graph` makes the item; the JSON `id` is the model document's id, distinct from the item name.)
- Updating `lastModifiedAt` (and bumping `version`) is part of the writing discipline — both should be refreshed.
- Don't mix up `constants.color3` (rgb, vec3 output) with `constants.color4` (rgba, vec4 output). Wiring the wrong one into a vec4 socket type-fails silently. Cross-reference the schema entry's port table.

## C — Create a PBR shader graph and assign it to the selected mesh

User: "Make the selected mesh use a new Glass shader graph."

> **How this actually works.** A `pbr` shader graph **doesn't generate a MaterialType on its own.** The editor's codegen writes GLSL files named after the graph (`<Graph>.vert.glsl` and `<Graph>.frag.glsl`); those files have to be the shader children of a matching-name PhysicallyBased MaterialType for the engine to render anything. So the prerequisite for a PBR graph is: a `PhysicallyBased` MaterialType **renamed to match the graph**, with its two shader files **also renamed to match**.

CHAIN (PBR — fully automatable)

1. `search_entities` — confirm the user has a Node3D selected (or ask which mesh).
2. **Get-or-duplicate the PhysicallyBased MaterialType.** Two branches:

    - **Branch A — fresh project:** `create_material("PhysicallyBased")` → creates MaterialType + `PhysicallyBasedMaterial` + shader files. Then `set_property(target_kind='resource', resource_name="PhysicallyBased", resource_type="material type", property_name="Name", value="Glass")` to rename the MaterialType. Studio cascades the rename to the shader files. Material instance remains `PhysicallyBasedMaterial`.
    - **Branch B — project already has a PhysicallyBased MaterialType** (returns "already exists" from `create_material`): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="Glass")`. Always pass `new_name` explicitly. Material instance becomes `PhysicallyBased_1Material`.

    Then **always** rename the Material instance (this step is REQUIRED, not optional — Studio doesn't auto-rename it to match the MaterialType):
    - Branch A: `set_property(target_kind='resource', resource_name="PhysicallyBasedMaterial", resource_type="material", property_name="Name", value="GlassMaterial")`.
    - Branch B: `set_property(target_kind='resource', resource_name="PhysicallyBased_1Material", resource_type="material", property_name="Name", value="GlassMaterial")` (or whatever suffix the duplicate created — confirm via list).
3. **Author the graph.** `create_shader_graph(name="Glass")` + `set_shader_graph_model(name="Glass", model_json=...)` with the worked example from `shader-graph-glass-look` (or whichever effect recipe matches the request).
4. **Assign the material to the mesh.** `set_property(target_kind='node', node="<selected mesh>", property_name="Mesh Material", value="GlassMaterial")`.
5. **Tell the user:** "Open the Glass shader graph in the editor — that triggers codegen which overwrites `Glass.vert.glsl` / `Glass.frag.glsl` with the JSON-described shader. The material on your mesh will pick up the new shaders automatically. Run Preview to see any time-driven effects animate."

CHAIN (fullscreen — simpler)

For `graphType: "fullscreen"` graphs, the prerequisite doesn't apply — fullscreen graphs run as post-FX in render passes, not on meshes. Just `create_shader_graph` + `update_shader_graph` and tell the user where to use it.

PITFALLS
- Don't try to set `Mesh Material` to the shader graph's name directly — the shader graph is not a material reference. The material reference is to a Material instance (created in step 2 from the PhysicallyBased asset).
- The graph name, MaterialType name, and shader-file basenames must all match. If you set the graph to `Glass` but leave the MaterialType as `PhysicallyBased`, the editor writes `Glass.frag.glsl` but the MaterialType still points at `PhysicallyBased.frag.glsl` — nothing visible changes.
- Multiple PBR-derived MaterialTypes can coexist with different names — each shader graph gets its own. The underlying `PhysicallyBased` asset can be `create_material`'d multiple times; just rename each to a distinct name immediately.
- If the user's preference for the Shader Graph Editor is disabled, step 3 fails — surface the remediation suggestion from `validation_failed` and ask them to enable it.
- **Time-driven effects animate while Studio Preview is playing.** `builtin.time` reads the engine's `kzTime` fixed uniform, which advances per-frame as Preview renders. Bias time-driven chains around a non-zero midpoint (e.g., `0.5 + 0.5*sin(t*freq)`) so the t=0 evaluation reads visibly the first frame instead of dead-black — see `shader-graph-time-driven-effects-need-nonzero-t0`.

## When NOT to use these combos

- For built-in materials (PBR, Phong, Unlit, etc.), `create_material(material_type="...")` is the direct path — no shader graph involved. Shader graphs are for custom effects beyond the built-in catalog.
- If the user asks for a one-line effect ("just make it red"), set the material's properties directly (`set_property(target_kind='resource', ...)`) rather than authoring or modifying a graph.
