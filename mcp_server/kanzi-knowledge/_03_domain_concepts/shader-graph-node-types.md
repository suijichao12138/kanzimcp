---
title: Shader Graph node-type catalog (curated)
description: Common node IDs, their input/output ports, and properties for authoring ShaderGraphModel JSON. Covers constants, builtins, common math ops, material context inputs, texture sampling, and output nodes.
tags: [shader-graph, nodes, ports, catalog, fullscreen, pbr, texture, material]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [out_0, out_1, out_2, out_3, out_4, out_5, in_0, in_1, in_2, in_3, in_4, in_5, result, x, y, z, w, r, g, b, a, int, uv, u, v, time, tiling, offset, input, alpha, color, pbr, vec3_vec3_float, tangent, bitangent, normal, metalness, roughness, emissive, strength, pos, repeat, clamp, mirror, linear, nearest, rgba, out_normal, out_tangent, out_bitangent, out_x, out_y, out_z, type, mul, sub, div, neg, norm]
---
Curated Shader Graph node catalog

Node type IDs are dot-namespaced. Edges reference **port IDs** (`out_0`, `in_0`), not the display name. Each port also has a `name` for UX; both are listed here.

**Type IDs use full words, no abbreviations.** `math.multiply` (not `math.mul`), `math.subtract` (not `math.sub`), `math.divide` (not `math.div`), `math.negate` (not `math.neg`), `math.normalize` (not `math.norm`). The catalog is closed: unknown `type` strings render on canvas but produce broken shaders. See `shader-graph-math-ops-catalog-is-closed`.

**To extract a component from a vector, use the source node's per-component output ports** — no splitter node exists. `builtin.uv.out_1` is the U-channel (float). `constants.vec2.out_1` is the x-channel. `texture.texture.out_1`..`out_4` are r/g/b/a as floats. See each section's table.

CONSTANTS
| Type ID | Properties | Output ports |
|---|---|---|
| `constants.scalar` | `a: number` | `out_0` (`result`, float) |
| `constants.int` | `a: int` | `out_0` (`result`, int) |
| `constants.vec2` | `a: number`, `b: number` | `out_0` (`result`, vec2), `out_1` (`x`, float), `out_2` (`y`, float) |
| `constants.vec3` | `a, b, c: number` | `out_0` (`result`, vec3), `out_1..out_3` (`x`, `y`, `z`, float) |
| `constants.vec4` | `a, b, c, d: number` | `out_0` (`result`, vec4), `out_1..out_4` (`x`, `y`, `z`, `w`, float) |
| `constants.color3` | `r, g, b: number` (0–1) | `out_0` (`result`, vec3) |
| `constants.color4` | `r, g, b, a: number` (0–1) | `out_0` (`result`, vec4) |

Property values use the wrapped shape `{ "type": "number", "value": 0.5 }`. For `int`, use `"type": "int"`.

BUILTIN CONTEXT INPUTS (read-only, sourced from the rendering context)
| Type ID | Output ports |
|---|---|
| `builtin.uv` | `out_0` (`uv`, vec2), `out_1` (`u`, float), `out_2` (`v`, float) |
| `builtin.time` | `out_0` (`x`, displayName "Seconds", float) — reads the engine's `kzTime` fixed uniform, seconds since shader bind. Advances each frame while Studio Preview is playing. Bias t=0 evaluations toward a non-zero baseline so the surface reads on the first frame; see `shader-graph-time-driven-effects-need-nonzero-t0`. |

BUILTIN UTILITY NODES (take inputs; not context sources)
| Type ID | Ports |
|---|---|
| `builtin.tilingoffset` | inputs: `in_0` (`uv`, vec2), `in_1` (`tiling`, vec2), `in_2` (`offset`, vec2); output: `out_0` (`result`, vec2) |
| `builtin.combine4` | inputs: `in_0..in_3` (`r`/`g`/`b`/`a`, float); output: `out_0` (`result`, vec4) |
| `builtin.rgb` | inputs: `in_0` (`input`, vec3 or vec4); output: `out_0` (`result`, vec3) |

MATH OPS — common subset
All have one or two input ports and a single output `out_0` (`result`). The editor selects a typed variant (float/vec2/vec3/vec4) at compile time based on connections; you don't pick the variant in JSON.

| Type ID | Inputs |
|---|---|
| `math.add`, `math.subtract`, `math.multiply`, `math.divide` | `in_0` (`a`), `in_1` (`b`) |
| `math.min`, `math.max`, `math.power`, `math.distance`, `math.dot`, `math.cross`, `math.reflect` | `in_0` (`a`), `in_1` (`b`) |
| `math.lerp`, `math.mix` | `in_0` (`a`), `in_1` (`b`), `in_2` (`alpha`) |
| `math.clamp` | `in_0` (`value`), `in_1` (`minVal`), `in_2` (`maxVal`) |
| `math.sin`, `math.cos`, `math.exp`, `math.abs`, `math.negate`, `math.length`, `math.normalize` | `in_0` (`a` or `inValue`) |

`math.lerp`/`math.mix` follow `a + alpha * (b - a)`; the typed variant for color interpolation is `vec3_vec3_float` (a=vec3, b=vec3, alpha=float). Alpha is always float regardless of a/b type.

MATERIAL CONTEXT INPUTS (PBR graphs only — read surface state)
Most of these nodes have **no inputs** — they read the per-fragment surface context the engine supplies. The one exception is `material.bitangent`, which is a derived utility taking the surface normal and tangent as explicit inputs (called out in the table). All are only meaningful in a `graphType: "pbr"` graph (a fullscreen graph has no surface).

| Type ID | Output ports |
|---|---|
| `material.normal` | `out_0` (`out_normal`, vec3), `out_1..out_3` (`out_x`/`out_y`/`out_z`, float) — surface normal in world space |
| `material.tangent` | `out_0` (`out_tangent`, vec3), `out_1..out_3` (`out_x`/`out_y`/`out_z`, float) |
| `material.bitangent` | inputs: `in_0` (`normal`, vec3), `in_1` (`tangent`, vec3); output: `out_0` (`out_bitangent`, vec3). Required inputs — does not derive from context alone. |
| `material.worldpos` | `out_0` (`pos`, vec3), `out_1..out_3` (`posX`/`posY`/`posZ`, float) |
| `material.camerapos` | `out_0` (`pos`, vec3), `out_1..out_3` (`posX`/`posY`/`posZ`, float) |
| `material.viewdir` | `out_0` (`viewDir`, vec3) — from camera toward surface |

Fresnel pattern: `math.dot(material.normal, material.viewdir)` → `math.abs` → `math.subtract(1.0, x)` → `math.power(x, exponent)`. Drives an edge-glow term you can add to emissive.

TEXTURE NODES
| Type ID | Inputs | Outputs | Properties |
|---|---|---|---|
| `texture.texture` | `in_0` (`uv`, vec2) | `out_0` (`rgba`, vec4), `out_1..out_4` (`r`/`g`/`b`/`a`, float) | `textureResource` (resource, the Kanzi Texture asset), `textureSlot` (enum `"0".."3"`), `wrapMode` (enum `repeat`/`clamp`/`mirror`), `filterMode` (enum `linear`/`nearest`) |
| `texture.normalmap` | `in_0` (`uv`, vec2), `in_1` (`textureIndex`, int), `in_2` (`strength`, float), `in_3` (`worldNormal`, vec3) | `out_0` (`result`, vec3) | — |
| `texture.unpacknormal` | `in_0` (`normalSample`, vec4), `in_1` (`strength`, float; default 1), `in_2` (`worldNormal`, vec3) | `out_0` (`result`, vec3) | — |

`texture.texture.properties.textureResource` value uses `{ "type": "resource", "value": "<resource id or path>", "resourceType": "texture" }`. `textureSlot`/`wrapMode`/`filterMode` use the wrapped enum shape `{ "type": "enum", "value": "0" }`.

OUTPUTS — one per graph

`output.output` — used by `graphType: "fullscreen"`. Single input:
| Port | Name | Type |
|---|---|---|
| `in_0` | `color` | vec4 |

`output.material_output` — used by `graphType: "pbr"`. Multiple optional inputs; only `in_0` is required:
| Port | Name (engine field) | Type | Notes |
|---|---|---|---|
| `in_0` | `baseColor` | vec4 | Required. Engine accepts vec4 (rgba); vec3 sources auto-promote with alpha=1. |
| `in_1` | `metalness` | float | Engine field is `metalness` (displayName "Metallic"). |
| `in_2` | `roughness` | float | |
| `in_3` | `normal` | vec3 | **Codegen-rejected.** Port retained for backward compatibility with saved graphs; PBR pipeline computes the normal externally (outside `Material()`), so writes here are silently dropped. Do not author this port — normal perturbation is an engine-pipeline concern, not a graph-authoring concern. |
| `in_4` | `emissive` | vec3 | |
| `in_5` | `ambientOcclusion` | float | |

A valid graph has **exactly one** output node whose type matches `metadata.graphType`. Authoring `output.output` in a `pbr` graph (or vice versa) produces a model the editor accepts but won't render.

DATA-TYPE FLOW NOTES
- `output.output.in_0` is **vec4**. Feed it from `constants.color4`, `constants.vec4`, `builtin.combine4`, or a `math.*` op whose chosen variant outputs vec4.
- Wiring `constants.vec3` directly into `output.output.in_0` won't typecheck. Either use `constants.color4`/`constants.vec4`, or extend the vec3 to vec4 via `builtin.combine4` (R=x, G=y, B=z, A=1).
- `math.lerp` between two `constants.color3` outputs produces vec3. Same caveat: wrap to vec4 before output.
- `output.material_output.in_0` (baseColor) is **vec4** — same rules. The other PBR inputs are scalar/vec3; `texture.texture` outputs can be split component-wise (`out_1..out_4`) when feeding floats.
- `material.*` context nodes are PBR-intended but **also compile in fullscreen graphs with meaningless values**. The codegen resolves `material.normal` to the engine's `inNormal` varying, `material.viewdir` to `inViewDirection`, etc. — these exist on a fullscreen quad too, but the quad has a single normal facing the camera and no per-pixel view-direction variation. So any view-dependent math (fresnel, Schlick, Beckmann, N·V chains) reads as a CONSTANT across the entire screen and the demo renders as a uniform gray / colour. The graph compiles cleanly — there is no error to catch the mistake. See the rule below.

- **For view-dependent demos in a fullscreen graph**, do NOT wire `material.normal` / `material.viewdir` — they're constant on a fullscreen quad. Use `builtin.uv.out_1` (the U channel, `[0..1]` left-to-right) or `out_2` (V, bottom-to-top) as a `cosTheta` / dot-product stand-in. The demo will trace the curve across the screen as a gradient, which is what the user actually wants to see. If the user explicitly wants a real view-dependent effect (fresnel rim, glass-look, SSS), switch the graph to `pbr` and tell them to apply it to a curved mesh (sphere, torus) — `material.*` only do useful work in PBR + on curved geometry.

ADDITIONAL NODE TYPES (covered elsewhere)
`custom.glsl_code` — user-authored inline GLSL. Inputs/outputs are derived from the GLSL function signature (with `in` / `out` / `inout` parameter qualifiers and the return type), not from static catalog metadata. See `glsl-code-node-rules` for the schema, port resolution, banned-pattern catalog, and worked-example recipes (Beckmann distribution, cheap subsurface scattering, FBM noise). Call `validate_glsl_code(source)` before `update_shader_graph` to lint the GLSL pre-flight.

Don't invent type IDs that aren't in this catalog or in `glsl-code-node-rules`. Unknown types may **appear on the canvas** (the editor accepts them in the model JSON and renders the node) but codegen has no GLSL function bound to them and the resulting shader fails to compile or produces wrong output. "Node visible on canvas" is not a success signal — verify every type against this catalog. See `shader-graph-math-ops-catalog-is-closed` error-correction entry for the most common case.
