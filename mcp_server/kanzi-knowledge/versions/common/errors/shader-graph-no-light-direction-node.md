---
title: Error — assuming a light-direction node exists in shader graphs
description: No `material.lightdir` (or equivalent) node exists in the Shader Graph editor catalog. Light-direction-dependent shading (cel-shading, custom lambertian, NdotL ramps) is not authorable today and is on the rendering team's roadmap.
tags: [error, shader-graph, light, lightdir, ndotl, cel-shading, missing-nodes, lambertian]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [lightdir, ndotl, lambertian, normal, type]
---
No light-direction node in the Shader Graph catalog

SYMPTOM
Trying to author cel-shading, custom lambertian shading, or any NdotL-based lighting in a shader graph by referencing a light-direction node:

```json
{ "id": "node_light", "type": "material.lightdir", ... }
{ "id": "node_light", "type": "light.direction", ... }
{ "id": "node_light", "type": "scene.light", ... }
```

No such node exists. The model loads; the editor accepts the node and **renders it on the canvas** (unknown `type` strings render too, using whatever ports the JSON declares); but codegen has no GLSL function bound to it, so downstream `math.dot(material.normal, ???)` either dangles or produces wrong results. The presence on the canvas makes this failure especially misleading — looks like it worked. See `shader-graph-math-ops-catalog-is-closed` for the general pattern.

CORRECTION
For requests like "cel-shading," "toon shading," or "NdotL-based rim," substitute a **view-direction-dependent** approximation that uses `material.viewdir` instead:

```
math.dot(material.normal, material.viewdir) → math.abs → math.subtract(1, x) → math.power(x, exponent)
```

This is a **fresnel** term — bright at silhouettes, dark facing the camera. It approximates rim-lit looks well visually. See `shader-graph-fresnel-rim` recipe for the worked example.

Be explicit with the user: "There's no light-direction node in the Shader Graph editor today, so I can't author true NdotL-based cel-shading. I can give you a view-dependent rim-light approximation that reads as cel-shaded in many cases — would that work?"

WHY
The editor's `material.*` node family (defined in `NodeTypeCatalog.json`) exposes surface context — normal, tangent, bitangent, world position, camera position, view direction — but **not** light direction, light color, or per-light state. Adding these is a rendering-team concern (Maciej Czekoński / Henkka discussions); it's known and on the roadmap, but not authorable in the graph today.

Authoring `output.material_output` with hand-rolled NdotL math is also blocked because the PBR pipeline runs lighting outside the user's `Material()` function — there is no insertion point for replacing the lighting computation from the graph.

WHEN TO REDIRECT TO ENGINE / CUSTOM SHADER
If the user genuinely needs NdotL-based shading (e.g., a stylized toon look where the silhouette is irrelevant), the right tool today is `create_material_type_with_shaders` — a hand-authored GLSL fragment shader that has full access to the lighting context. Tell the user this trade-off explicitly: graph nodes are easier to maintain but limited to view-dependent / surface-context effects; custom shaders are harder but unbounded.
