---
title: Error — inventing or mis-naming math nodes in shader graphs
description: The Shader Graph math catalog is closed at 21 named operations with full-word IDs (math.multiply, not math.mul). The editor silently accepts unknown `type` strings and renders them on canvas, but codegen has no GLSL function bound, so the assembled shader fails or emits placeholder output. Three common failure modes - inventing missing ops (math.floor / math.step / math.fract / math.smoothstep), abbreviating names (math.mul / math.sub / math.div), and inventing "splitter" helpers (math.split_vec2). Use catalog names, use clamp/sin tricks for missing ops, use the source node's per-component output ports for splitting.
tags: [error, shader-graph, math, floor, step, fract, smoothstep, mul, split, missing-nodes, codegen-failure]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [floor, step, fract, smoothstep, sign, mod, mix, lerp, clamp, type, mul, sub, div, neg, norm, pow, split_vec2, split_vec3, split_vec4, swizzle, nDotV, out_0, out_1, out_2, out_3, out_4, x, y, z, w, r, g, b, a, u, v, posX, posY, posZ, out_x, out_y, out_z, tangent, camerapos]
---
Don't invent or mis-name shader-graph math node types

SYMPTOM
Generating a shader graph model that references a math operation by an ID the editor doesn't know. The model loads, the editor accepts it, the fabricated nodes **appear on the canvas** — but codegen has no GLSL function bound to them. The compiled shader either fails to build or produces wrong output. The user sees nodes on the graph but a broken render (typically black for a fullscreen graph, or a default-shaded surface for a PBR graph). The presence of the node on the canvas makes this failure especially misleading — it looks like the AI did the right thing.

Three flavours of the same mistake:

1. **Inventing missing ops.** Reaching for `math.floor`, `math.step`, `math.fract`, `math.smoothstep`, `math.sign`, `math.mod` — none of which exist. These are GLSL built-ins; they have not been promoted to graph nodes.

2. **Abbreviating names.** Using `math.mul`, `math.sub`, `math.div`, `math.neg`, `math.norm`, `math.pow` — the catalog uses **full words**: `math.multiply`, `math.subtract`, `math.divide`, `math.negate`, `math.normalize`, `math.power`. The full-name convention has no exceptions in this catalog. Even single-syllable operations spell out: `math.add` is the only one that happens to look like an abbreviation, and it isn't.

3. **Inventing splitters.** Reaching for `math.split_vec2`, `math.split_vec3`, `math.split_vec4`, `math.swizzle`, `builtin.split` — to extract a component (x, y, z, w / r, g, b, a / u, v) from a vector. **No splitter exists.** Vector source nodes already expose their components as additional output ports (see CORRECTION below).

CORRECTION

**The complete math catalog is exactly these 21 IDs.** Anything else does not exist:

`math.add`, `math.subtract`, `math.multiply`, `math.divide`,
`math.min`, `math.max`, `math.power`, `math.distance`,
`math.dot`, `math.cross`, `math.reflect`,
`math.lerp`, `math.mix`, `math.clamp`,
`math.sin`, `math.cos`, `math.exp`,
`math.abs`, `math.negate`, `math.length`, `math.normalize`.

**To extract a component from a vector, use the source node's per-component output ports**, not a fabricated splitter:

| Source node | Vector output | Per-component outputs |
|---|---|---|
| `builtin.uv` | `out_0` (uv, vec2) | `out_1` (`u`, float), `out_2` (`v`, float) |
| `constants.vec2` | `out_0` (result, vec2) | `out_1` (`x`, float), `out_2` (`y`, float) |
| `constants.vec3` | `out_0` (result, vec3) | `out_1`..`out_3` (`x`, `y`, `z`, float) |
| `constants.vec4` | `out_0` (result, vec4) | `out_1`..`out_4` (`x`, `y`, `z`, `w`, float) |
| `texture.texture` | `out_0` (rgba, vec4) | `out_1`..`out_4` (`r`, `g`, `b`, `a`, float) |
| `material.normal` / `tangent` | `out_0` (vec3) | `out_1`..`out_3` (`out_x`, `out_y`, `out_z`, float) |
| `material.worldpos` / `camerapos` | `out_0` (vec3) | `out_1`..`out_3` (`posX`, `posY`, `posZ`, float) |

So "the U channel of UV as a float" is `edge.sourcePortId: "out_1"` on a `builtin.uv` node — no splitter node in between. See the full port table in `shader-graph-node-types`.

WORKAROUNDS for genuinely missing ops

- **`floor(x)` / `fract(x)` for per-cell or tiling patterns.** No direct node. Instead:
  - For binary stripe-style patterns, drive `math.sin(x * frequency)` into `math.clamp(sin * 100, 0, 1)` — the sharpened sine collapses to a near-0/1 step. See `shader-graph-procedural-stripes` recipe.
  - For genuine cell indexing or anything more complex, use `custom.glsl_code` with the GLSL primitive directly (see `glsl-code-node-rules`).

- **`step(edge, x)` — hard threshold.** No direct node. Use `math.clamp((x - edge) * 100, 0, 1)`. Same trick as above: multiply the offset by a large constant, clamp to 0..1.

- **`smoothstep(a, b, x)` — Hermite-smoothed threshold.** No direct node. For a soft transition, use `math.clamp((x - a) / (b - a), 0, 1)` — this is linear smoothstep without the Hermite shaping, but reads similar in most uses.

- **`sign(x)` — -1/0/+1.** No direct node. `math.clamp(x * 1e6, -1, 1)` approximates it where you can tolerate the discontinuity not being exactly at 0.

- **`mod(x, y)` — modulo.** No direct node. For periodic patterns, prefer driving `math.sin` / `math.cos` by `x * 2π / period` and using their natural periodicity rather than constructing modulo.

- **Multiple GLSL built-ins in one chain.** If you find yourself wanting two or three missing primitives in the same effect (e.g. `floor` + `fract` + `step`), that's the signal to use `custom.glsl_code` for the whole chunk rather than chaining workarounds.

WHY
The editor's node catalog is defined in `material-editor/packages/material-editor/src/data/NodeTypeCatalog.json` and exposed through `node-type-registry.ts`. Unknown `type` strings in the model JSON are not parse errors — the editor renders the node on the canvas using whatever ports/properties the JSON declares. But there's no GLSL function backing it, so codegen produces a shader that either fails to compile or emits placeholder code. The 21 ops above are the complete set as of schema version 2.1.0.

If you genuinely need a primitive outside this list, the right tool is `custom.glsl_code` — see `glsl-code-node-rules` for the schema and `shader-graph-glsl-code-*` recipes for worked examples.

VERIFICATION
Do not rely on "the node appears on the canvas" as success — unknown types render too. Before authoring any non-trivial graph, mentally cross-reference every `node.type` value against the table in `shader-graph-node-types`. If a type isn't listed there, **it doesn't exist** — pick a real catalog name, a workaround chain, or a `custom.glsl_code` node.
