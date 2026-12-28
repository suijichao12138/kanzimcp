---
title: Error — splitting a computed vec output into per-channel scalars (no splitter node exists)
description: There is no vector-splitter / channel-extract node in the Shader Graph catalog. Per-channel access is ONLY available on source nodes that explicitly publish `out_1..out_N` ports (constants.vec*, builtin.uv, material.*, texture.texture). All computed vec outputs — `math.*`, `builtin.rgb`, `builtin.combine4`, `custom.glsl_code` return values — expose only ONE output port. Recurring failure mode: assuming any vec output has `out_1/out_2/out_3` per-channel sub-ports.
tags: [error, shader-graph, builtin-rgb, splitter, channel-extract, swizzle, per-channel, grain, custom-glsl, out_return]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [out_0, out_1, out_2, out_3, out_4, in_0, in_1, in_2, in_3, r, g, b, a, x, y, z, w, type, pbr, color, combine4, rgb, out_return]
---
No vector splitter node in the Shader Graph catalog

**THE UNIVERSAL RULE.** Computed vector outputs have **exactly one output port** (`out_0`, or `out_return` for `custom.glsl_code`). They cannot be split into per-channel scalars at the wire level. This applies to:

- Every `math.*` op (`math.lerp`, `math.add`, `math.multiply`, etc.) — single `out_0`.
- `builtin.rgb`, `builtin.combine4`, `builtin.tilingoffset` — single `out_0`.
- `custom.glsl_code` — single `out_return` for the return value (plus one port per explicit `out <T> <n>` parameter, if any). A `vec3 main(...)` exposes only `out_return`; there are NO `out_1`/`out_2`/`out_3` per-channel sub-ports regardless of return arity.
- Every other node whose output port is not explicitly listed below.

**Per-channel reads exist ONLY on source nodes** that publish `out_1..out_N` ports alongside `out_0` (the channel breakdowns are catalog metadata, not derived at runtime):

| Source node | Per-component outputs |
|---|---|
| `constants.vec2` | `out_1` (x), `out_2` (y) |
| `constants.vec3` | `out_1..out_3` (x, y, z) |
| `constants.vec4` | `out_1..out_4` (x, y, z, w) |
| `builtin.uv` | `out_1` (u), `out_2` (v) |
| `material.normal`, `material.tangent`, `material.worldpos`, `material.camerapos` | `out_1..out_3` (x/y/z components) |
| `texture.texture` | `out_1..out_4` (r, g, b, a as floats) |

`constants.color3` / `constants.color4` deliberately do **not** expose per-component outputs — author the color as `constants.vec3` / `constants.vec4` if you need per-channel access at the source.

SYMPTOM
The graph loads and the canvas renders, but codegen produces errors like:

```
Disconnected input port "g" with no default.
Disconnected input port "b" with no default.
Warning: Edge references unknown port "out_1" on node "<X>"
Warning: Edge references unknown port "out_2" on node "<X>"
Warning: Edge references unknown port "out_3" on node "<X>"
```

…and the JSON has a node with a vec output wired as if it had per-channel output ports:

```json
{ "sourceNodeId": "node_X", "sourcePortId": "out_1", ... },  // expecting "red"
{ "sourceNodeId": "node_X", "sourcePortId": "out_2", ... },  // expecting "green"
{ "sourceNodeId": "node_X", "sourcePortId": "out_3", ... }   // expecting "blue"
```

Where `node_X` is any of:
- A `math.*` op that returns a vec (`math.lerp`, `math.add`, `math.mix`, …).
- `builtin.rgb` (a JOINER — 3 floats → vec3; despite the name it does not split).
- `builtin.combine4` (a JOINER — 4 floats → vec4).
- A `custom.glsl_code` node whose `main()` returns `vec3` / `vec4`. The return is **always** the single `out_return` port — never split into `out_1`/`out_2`/…

Edges with unknown port IDs are silently dropped on load (warnings, not errors), then downstream consumers report their inputs as disconnected.

WHY THIS HAPPENS
- `builtin.rgb`'s display name suggests "RGB" and invites reading it as the inverse of `builtin.combine4`. It is **not**. Both nodes are **joiners**: `combine4` is 4 floats → vec4, `rgb` is 3 floats → vec3. Neither splits anything.
- `math.lerp(color3, color3) → color3` looks like a value with channels, but the result is exposed only as `out_0`.
- A `custom.glsl_code` function returning `vec3` produces a single `out_return` port — even though the value semantically has r/g/b channels.
- The catalog has no `vector.split`, `swizzle.r`, `channel.extract`, or equivalent node.

CORRECTION PATTERNS

**Pattern 0 — first, check if you need to split at all.** Most "I need to split a vec3/vec4" intuitions are actually solvable without splitting. **`builtin.combine4` is the recurring trap** — it takes four independent floats (r, g, b, a), so any time you wire a vec3 into one of its float input ports the editor either drops the edge or leaves the other channels disconnected and the shader fails to compile with `Disconnected input port "g"/"b" with no default`. **Almost no shader-graph effect should ever wire a `builtin.combine4`.**

- **Adding alpha=1 to a vec3 to feed `output.material_output.in_0`?** Don't. `output.material_output.in_0` (vec4 baseColor) **auto-promotes a vec3 source to vec4 with alpha=1** — connect the vec3 directly, no `builtin.combine4` needed. Same for `output.output.in_0` in fullscreen graphs.
- **Adding a NON-1 alpha to a vec3 (custom transparency mask, SDF mask, dissolve mask) to feed `output.material_output.in_0` or `output.output.in_0`?** Don't use combine4. **Compute the vec4 inside the `custom.glsl_code` node** that already produces the color — change its signature to return `vec4` and emit `return vec4(rgb, alpha);` inline. The alpha is part of the color output; author it where the color math lives. This is the canonical pattern for rounded-rect cards, dissolve effects, SDF shapes, etc. that need transparent regions.
- **Mixing two colors and then perturbing the result?** Use vector math on the whole vector (`math.add(vec3, vec3)`, `math.multiply(vec3, vec3)`) — see Pattern A.
- **Returning a vec3 from `custom.glsl_code` but the downstream needs vec4?** Either make the GLSL function return `vec4` directly (`return vec4(rgb, 1.0);`), or rely on auto-promotion at the output port. Don't split-and-recombine.

`builtin.combine4` is correct in exactly one situation: **four independently-computed scalar values** (four separate `constants.scalar` nodes, or four separate `math.*` chains each producing a float) that genuinely need merging. If even one of your "channels" is itself a vec3/vec4 or comes from a `custom.glsl_code` return, combine4 is the wrong tool. Use Pattern 0 instead.

If after Pattern 0 you still genuinely need per-channel scalars, use Pattern A / B / C below.

**Pattern A — broadcast a scalar to a vec and use vector math.** If the goal is "add a scalar grain to a color" (common request), don't try to split-add-recombine. Build a vec3/vec4 grain offset and add it to the color in one op:

```
math.add(in_0 = lerpResult_vec3, in_1 = grainVec3) → out_0 = vec3
```

Where `grainVec3` is built by routing the scalar grain into all three inputs of `builtin.rgb`:

```
edges:
  grain.out_0 → rgb_grain.in_0   // r
  grain.out_0 → rgb_grain.in_1   // g
  grain.out_0 → rgb_grain.in_2   // b
  rgb_grain.out_0 → add.in_1     // vec3
  lerp_result.out_0 → add.in_0   // vec3
```

For vec4, use `builtin.combine4` the same way (route grain into in_0/in_1/in_2 for r/g/b, and a `constants.scalar(0)` into in_3 for alpha so the alpha isn't perturbed).

**Pattern B — do the work upstream, before the join.** If you genuinely need different math per channel (e.g., red and blue get different post-process), run three parallel lerp chains over the source `constants.color3`'s per-component outputs… except `constants.color3` doesn't expose them. So either author each channel as a separate `constants.scalar` from the start, or use `constants.vec3` (which does expose `out_1..out_3`) and treat it as a color.

**Pattern C — drop into a `custom.glsl_code` node.** When the math is fundamentally per-channel and structural rewrites don't help, write a small `custom.glsl_code` node that takes the vector input and emits the processed vector output. The GLSL body has full swizzle access (`v.r`, `v.gb`, etc.); see `glsl-code-node-rules` for the schema. Keep this as a last resort — graph-native patterns are easier for the user to inspect and tweak.

CHECKLIST BEFORE WRITING THE MODEL
- Every `sourcePortId` on an edge maps to a real `out_*` port in the source node's catalog row.
- Edges out of `math.*` ops, `builtin.combine4`, `builtin.rgb`, and `output.*` use **only `out_0`**.
- Per-channel reads come from `constants.vec*`, `builtin.uv`, `material.*` (non-derived), or `texture.texture` only.
- "I need the green channel of a computed color" → restructure so green is computed as a scalar upstream, OR use a `custom.glsl_code` node.
