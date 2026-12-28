---
title: Error — creating a PBR shader graph without pre-creating a matching MaterialType
description: A PBR shader graph by itself doesn't produce a renderable material. The editor's auto-wire requires a `PhysicallyBased` MaterialType already in the project, renamed to match the graph. Skipping this prerequisite produces "PBR auto-wire requires Material Type 'X' to already exist" and no usable output.
tags: [error, shader-graph, pbr, material-type, prerequisite, autowire, workflow]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [pbr, fullscreen, RimGlow, WarmGlow]
---
PBR shader graphs require a matching MaterialType to exist first

SYMPTOM
Authoring a PBR shader graph (`graphType: "pbr"`) by going straight to `create_shader_graph` + `update_shader_graph`, **without** first creating and renaming a PhysicallyBased MaterialType. The graph is created. The editor compiles the shader file. Then:

```
ShaderGraphEditor: PBR auto-wire requires Material Type 'RimGlow' to already exist in the project.
To set it up:
  1) Add a Material Type via Library → Material Types → Add Material Type from Library → Physically Based.
  2) Rename it to 'RimGlow'.
  3) In the Material Type's properties, enable any preprocessor that enables use of Textures (otherwise textures won't be visible).
  4) Click Generate.
```

No renderable material exists. The user can't assign anything to a mesh.

ROOT CAUSE
A `pbr` shader graph **does not generate a MaterialType.** The editor's codegen writes GLSL files named after the graph (`<Graph>.vert.glsl`, `<Graph>.frag.glsl`); the engine only finds them if there's already a `PhysicallyBased`-derived MaterialType **with matching name** whose shader-file children are those exact files. The MaterialType must exist before the graph compile, otherwise the auto-wire step has nothing to attach to.

Fullscreen shader graphs (`graphType: "fullscreen"`) **do not have this prerequisite** — they're post-FX render-pass targets, not material-asset shaders.

CORRECTION
**Always run this chain for PBR graphs.** Step 1 has two branches depending on whether the project already has a `PhysicallyBased` MaterialType.

1a. **Branch A — fresh project.** `create_material(material_type_name="PhysicallyBased")` creates MaterialType `PhysicallyBased`, Material instance `PhysicallyBasedMaterial`, shader files `PhysicallyBased.vert.glsl` / `PhysicallyBased.frag.glsl`.

1b. **Branch B — `PhysicallyBased` MaterialType already exists.** This is common when the project imported PBR materials. `create_material` returns "already exists" — do NOT retry. Instead: `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")`. **Always pass `new_name` explicitly** so the duplicate MaterialType is born with the right name. The duplicate creates a Material instance, typically named `PhysicallyBased_1Material` (or `_2`, `_3`... depending on how many duplicates pre-exist).

2. Rename the MaterialType to match the graph (skip in Branch B if you used `new_name`):
    - Branch A: `set_property(target_kind='resource', resource_name="PhysicallyBased", resource_type="material type", property_name="Name", value="<GraphName>")`. **Studio cascades the rename to the MaterialType's shader-file children automatically.**
    - Branch B: already done via `new_name` on `duplicate_resource`.

3. **Rename the Material instance — REQUIRED.** Studio's cascade does NOT rename the Material instance. Without this step the instance keeps a confusing name (`PhysicallyBasedMaterial` or `PhysicallyBased_1Material`), and downstream `set_property(target_kind='node')` references read wrong.
    - Branch A: `set_property(target_kind='resource', resource_name="PhysicallyBasedMaterial", resource_type="material", property_name="Name", value="<GraphName>Material")`.
    - Branch B: `set_property(target_kind='resource', resource_name="PhysicallyBased_1Material", resource_type="material", property_name="Name", value="<GraphName>Material")`. If the suffix isn't `_1`, list materials via `list_properties(target_kind='resource')` or check by elimination.

4. `create_shader_graph(name="<GraphName>")`.
5. `set_shader_graph_model(name="<GraphName>", model_json=...)`.
6. *(For the user)* Open the graph in the editor — codegen overwrites the shader files. Assign `<GraphName>Material` to the target mesh's `Mesh Material` property.

WHY THE GRAPH NAME MUST MATCH
The codegen writes files named `<graph.metadata.name>.vert.glsl` and `<graph.metadata.name>.frag.glsl`. The MaterialType's `VertexShader` and `FragmentShader` children point at file paths. If the MaterialType's children point at `PhysicallyBased.frag.glsl` but codegen writes `RimGlow.frag.glsl`, the MaterialType keeps using the old (untouched) PhysicallyBased file and the new file orphans. Renaming the MaterialType cascades its child file references — that's how the names sync up.

DETECTION CUE
If `update_shader_graph` succeeds for a PBR graph but the user then reports "the material is missing" / "the editor says auto-wire requires the MaterialType" / "I can't assign anything from the Material Type Library," this prerequisite was skipped. Do not retry `update_shader_graph` — that succeeded. Run steps 1–3 from CORRECTION (excluding `create_shader_graph` and `update_shader_graph` since those already happened), then ask the user to re-open the graph in the editor to retrigger auto-wire.

WHEN THIS DOES NOT APPLY
- `graphType: "fullscreen"` graphs — no MaterialType, no prerequisite.
- The user has already manually created the matching-name MaterialType in Studio before asking — confirm by checking the project tree or asking; if confirmed, skip steps 1–3 but still verify the MaterialType name matches the graph name exactly.
