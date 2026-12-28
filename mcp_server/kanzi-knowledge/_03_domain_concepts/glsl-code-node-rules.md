---
title: GLSL Code node — schema, port resolution, banned patterns
description: Authoring rules for the `custom.glsl_code` node — a user-authored GLSL function whose ports are derived from its parameter list. Covers schema, function-signature → port mapping, the entry-function rule, GLSL ES 3.0 constraints, and the banned-pattern catalog that protects against codegen breakage.
tags: [shader-graph, glsl-code, custom, glsl, ports, banned-patterns, codegen, schema]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [glslCode, functionName, glslCompiledCode, in_color, out_return, in_uv, in_time, in_t, in_thickness, in_normal, in_lightDir, in_roughness, in_alpha, in_strength, in_scale, in_noiseScale, in_, out_, out_exposure, inputs, outputs, hash, noise, fbm, value_noise, Beckmann, BlockGlslCode, BlockUserGlsl, fullscreen, pbr, mat, any, gl_, samplerCube, iResolution, iTime, iMouse, iChannel0, iChannel1, iChannel2, iChannel3, fragColor, mainImage, textureLod, surfaceTbn, surfaceNormal, surfaceWorldPos, surfaceUv, multiply, add, bias]
---
GLSL Code node — authoring rules

The `custom.glsl_code` node lets the user embed an inline GLSL function in a shader graph. Ports are derived from the function's parameter list and return type — no port metadata is hand-maintained. The editor parses the GLSL source, builds the port set, and the codegen renames the function and calls it from the assembled shader.

Use this node when an effect doesn't compose cleanly from the standard math/material nodes (FBM noise, Beckmann distribution, cheap subsurface scattering, custom tone mapping, etc.). For anything that DOES compose cleanly, prefer standard nodes — they round-trip better through the editor and give the user readable graphs.

NODE SCHEMA

```json
{
  "id": "node_glsl_X",
  "type": "custom.glsl_code",
  "name": "GLSL Code",
  "position": { "x": 400, "y": 200 },
  "properties": {
    "glslCode": { "type": "string", "value": "vec4 main(vec4 color) {\n  return color;\n}" },
    "functionName": { "type": "string", "value": "CustomNode" }
  }
}
```

- `glslCode` (string, required): the user GLSL source. Default: `vec4 main(vec4 color) {\n  return color;\n}` (identity passthrough).
- `functionName` (string, optional): display name shown in the editor. Doesn't affect codegen — the user's function gets renamed to `BlockGlslCode_<sanitized-node-id>` internally.
- `inputs` / `outputs` arrays are NOT specified on the node — they're derived from the GLSL function signature at codegen time.

PORT RESOLUTION FROM GLSL SIGNATURE

The editor finds a single "entry function" in the source and reads its parameter list. The mapping:

| GLSL parameter | Port type | Port ID | Port name |
|---|---|---|---|
| `in <T> <n>` (or bare `<T> <n>` — `in` is the default qualifier) | input | `in_<n>` | `<n>` |
| `out <T> <n>` | output | `out_<n>` | `<n>` |
| `inout <T> <n>` | **input AND output** with the same name | `in_<n>` + `out_<n>` | `<n>` |
| non-`void` return type | output | `out_return` | `return` |

**Supported GLSL types** (anything else → port skipped with a warning, code won't compile cleanly): `float`, `vec2`, `vec3`, `vec4`, `int`, `bool`, `sampler2D`.

**Edge target port IDs always carry the `in_` / `out_` prefix.** Example: a function `vec4 main(in vec2 uv, in float t) { ... }` produces ports `in_uv`, `in_t`, `out_return`. To wire a UV node into it: `targetPortId: "in_uv"`. To consume the return value: `sourcePortId: "out_return"`.

ENTRY-FUNCTION RULE

- **Single function in the source** → that function is the entry. Name it anything (`vec4 my_effect(...)`, `vec3 shade(...)`, etc.).
- **Multiple functions** → exactly one must be named `main`. The others are helpers (free to be called from `main`).
- If multiple functions exist and none is `main`, the editor reports "GLSL Code node has multiple functions but no main()" and the node produces no ports.

The user's entry function does **not** become the shader's `void main()`. The codegen wraps the assembled graph in its own `main()`. The user's function is renamed internally and called from that wrapper.

GLSL FLAVOR — DEPENDS ON GRAPH TYPE

The codegen prepends the appropriate version directive based on `graph.metadata.graphType`:

- `fullscreen` → `#version 310 es` + `precision mediump float;` (GLSL ES 3.10, mobile profile)
- `pbr` → `#version 460 core` + PBR includes (desktop GL 4.6)

**Write GLSL ES 3.10 unless you specifically need a PBR-only feature.** ES 3.10 compiles in both contexts; 4.6-core-only features (e.g. `bitfieldExtract`, `findMSB`) won't compile in fullscreen graphs.

BANNED PATTERNS

These are silently lethal — the editor's compile pass rejects them or the assembled shader fails to link. Never emit:

1. **Preprocessor directives:** `#version`, `#extension`, `#define`, `#include`, `#if`, `#ifdef`, `#pragma`. The codegen owns the preamble; user directives clash with it.
2. **File-scope storage qualifiers:** `uniform`, `in`, `out`, `varying`, `attribute` at top level. Uniforms come from the parameter system; varyings come from the host. The user's function operates on its parameters, period.
3. **A second top-level `void main()`:** the codegen already emits one. If you have multiple functions, name your entry `main` (the codegen renames it). Do NOT add an additional `void main()` that's meant to be the shader entry point.
4. **Shadertoy globals:** `iResolution`, `iTime`, `iMouse`, `iChannel0..3`, `gl_FragCoord`, `gl_FragColor`, `fragColor`, `mainImage(out vec4, vec2)`, `textureLod(iChannelN, ...)`. None of these exist in the Kanzi shader environment. Pass UV via an `in vec2 uv` parameter; pass time via an `in float t` parameter wired to `builtin.time.x`.
5. **Built-in `noise()` / `snoise()` / `noise2/3/4`:** GLSL ES 3.0 does NOT provide these. Define your own hash+value-noise helpers.
6. **`gl_*` builtins:** other than the standard ones available in the active flavor. When in doubt, just don't reach for `gl_`.

ALLOWED CONSTRUCTS

- Helper functions defined alongside the entry (`float hash(vec2 p) { ... }`, etc.). All functions in the source get extracted; helpers are emitted at file scope.
- `const` declarations at file scope or inside functions.
- `struct` definitions.
- `return` statements in helpers and in the entry function.
- Standard GLSL math: `sin`, `cos`, `pow`, `mix`, `smoothstep`, `clamp`, `dot`, `length`, `normalize`, `cross`, `reflect`, `refract`, `texture(sampler2D, vec2)`, etc.
- Local variables, loops with constant bounds, conditional expressions.

STRICT TYPE SAFETY

GLSL does **not** auto-convert between vector arities. Mixing `vec3 + vec4` is a compile error, NOT a silent broadcast.

- Cast up: `vec4(v3, 1.0)`, `vec3(v2, 0.0)`.
- Cast down: `v4.xyz`, `v3.xy`, `v4.r`.
- Float ↔ int: `float(i)`, `int(f)`.
- Boolean: comparisons return `bool`; use `bool` parameters cautiously (the type maps to `any` on the port and may not connect smoothly).

When porting Shadertoy or GLSL examples, audit every `+`/`-`/`*`/`/` for implicit-coercion assumptions and fix them with explicit constructors.

DISCONNECTED INPUTS

Input ports on a GLSL Code node that aren't wired to an upstream node **silently zero-default** at codegen — they become `0.0`, `vec2(0.0)`, `vec3(0.0)`, etc. No error. This is intentional (lets the user add optional inputs without forcing connections) but it also means a function that reads an `in vec3 baseColor` with no upstream sees `vec3(0.0)` and produces black. If the recipe relies on a specific default, wire it explicitly to a `constants.*` node — don't rely on the zero-default being meaningful.

OUTPUTS — RETURN VS `out` PARAMETERS

Two ways to expose outputs:

1. **Return a value** (cleanest for single-output functions): non-void return type creates an `out_return` port. Edges out of the node set `sourcePortId: "out_return"`.
2. **`out` parameters** (multi-output): `out vec3 albedo`, `out float alpha`, etc. Each creates an `out_<name>` port.

Mix freely. `inout` is rarely useful — prefer separate `in` and `out` parameters for clarity.

EXAMPLE — single function with return port

```glsl
vec3 fakeAO(in vec3 baseColor, in float strength) {
  float ao = 1.0 - strength;
  return baseColor * ao;
}
```

Resulting ports: `in_baseColor` (vec3), `in_strength` (float), `out_return` (vec3).

EXAMPLE — multiple functions, one entry named `main`

```glsl
float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float value_noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i),                hash(i + vec2(1.0, 0.0)), f.x),
             mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float main(in vec2 uv, in float scale) {
  return value_noise(uv * scale);
}
```

Resulting ports: `in_uv` (vec2), `in_scale` (float), `out_return` (float). `hash` and `value_noise` are extracted as helpers and emitted alongside the renamed entry.

EXAMPLE — `out` parameters for multi-channel output

```glsl
void splitToneMap(in vec3 hdrColor, out vec3 ldrColor, out float exposure) {
  ldrColor = hdrColor / (hdrColor + vec3(1.0));
  exposure = dot(hdrColor, vec3(0.2126, 0.7152, 0.0722));
}
```

Resulting ports: `in_hdrColor` (vec3), `out_ldrColor` (vec3), `out_exposure` (float). No `out_return` (return type is `void`).

JSON ESCAPING

The `glslCode` value is a JSON string. Escape newlines as `\n`, double quotes as `\"`, backslashes as `\\`. The editor parses the source after JSON decoding, so the GLSL parser sees real newlines. Keep the source readable — multi-line is encouraged — but remember the JSON escape pass.

MODIFYING AN EXISTING GLSL CODE NODE

When the user asks to change the behaviour of an existing GLSL Code node — "switch this to ridged FBM," "turn it into turbulence," "swap the cosine for a triangle wave," "add a `bias` input," "rewrite this to use a Schlick approximation instead of full Fresnel" — **edit the existing node's `glslCode` property in place**. Do NOT add a new GLSL Code node alongside the old one.

Standard pattern:
1. `get_shader_graph_model(name=<graph>)` — read the current JSON.
2. Locate the `custom.glsl_code` node the user is referring to (use `functionName` / `name` property, or the only one if there's a single GLSL Code node).
3. Mutate `properties.glslCode.value` to the new source. Keep the function signature compatible if the existing edges shouldn't break — same parameter names, same return type. If you must change the signature (renaming or removing a port), drop the edges that reference the removed/renamed port too.
4. `set_shader_graph_model(name=<graph>, model_json=<modified>)`.
5. (Optional pre-flight) `validate_glsl_code(source=<new glsl>)` before step 4 — cheaper feedback than the editor's compile pass.

Why not "add a new node":
- Leaves the original node orphaned in the graph (no incoming edges into the chain), which doubles compile cost, clutters the canvas, and signals "two versions of the same thing" rather than "this effect was changed."
- The graph's `metadata.lastModifiedAt` should reflect a content change, not an insertion.
- The user said "turn it into X" — that means transform, not add.

When to add a new GLSL Code node instead:
- The user explicitly says "add a second GLSL Code node" or "compose these two effects in series."
- The new function takes the existing one's output as input (compositional chain). Then the new node IS an addition, with an edge connecting them.
- The user wants A/B comparison ("keep the original, also show the new one") — rare; confirm before doing this.

If you're unsure whether to modify or add, ASK. "Modify the existing GLSL Code node, or add a new one alongside it?" is a one-line clarifier that takes seconds; the wrong choice takes minutes to clean up.

VALIDATION TOOL

Call `validate_glsl_code(source)` BEFORE `update_shader_graph` to catch banned-pattern violations early. The tool runs the banned-pattern catalog from this entry plus a port-resolution preview, returning structured errors with line numbers. Cheaper than waiting for the editor's compile pass to surface the failure indirectly via `nodeCompilationResults`.

VIEW-DEPENDENT FUNCTIONS IN A FULLSCREEN GRAPH

When the user asks for a view-dependent demo as a `fullscreen` graph — Schlick approximation, fresnel curve, Beckmann distribution, any `N · V`-driven effect — do NOT wire `material.normal` / `material.viewdir` into the GLSL Code node's inputs. They compile in fullscreen (no error), but the fullscreen quad has a fixed normal facing the camera and no per-pixel view-direction variation, so the dot product reads as 1 across the screen and the demo renders as a flat colour. The function math is fine; the demo is invisible.

Two correct authoring patterns:

1. **Use `builtin.uv` as a stand-in for `cosTheta`.** Wire `builtin.uv.out_1` (the U channel, range `[0..1]` left-to-right) into the GLSL function's `in cosTheta` parameter. The demo will trace the curve as a horizontal gradient across the screen, which is what the user actually wants to see. The screen plays the role of "varying angle" even though no surface is being rendered.

   ```
   builtin.uv  (out_1, float)  →  glsl_node.in_cosTheta
   F0 constant (out_0, float)  →  glsl_node.in_f0
   glsl_node   (out_return)    →  output.output (after tint multiply / colour wrap)
   ```

2. **Author it as a PBR graph instead.** If the user wants a *real* view-dependent effect (not a curve visualiser), the `fullscreen` request is the wrong choice — `material.*` only produces useful values on a curved mesh in a PBR graph. Tell the user: "View-dependent shading needs per-pixel surface variation. Switch this to `graphType: 'pbr'` and apply it to a sphere or imported mesh." Then follow the PBR PREREQUISITE chain in `shader-graph-workflow`.

The mistake mode to recognise: a fullscreen Schlick / fresnel / Beckmann graph wired through `material.normal` + `material.viewdir` produces a screen of uniform colour (typically the F0 / baseline value of the formula). If the user reports "I see a flat gray screen, no gradient," the wiring is wrong, not the GLSL.

WHEN TO PREFER STANDARD NODES INSTEAD

A GLSL Code node opaque-blocks visual editing. If a user wants to tweak the effect, they must read the GLSL — even if the math is `multiply` + `add`. Prefer standard nodes unless the operation is genuinely hard to compose: per-pixel noise, custom BRDF lobes, multi-iteration loops, function-pointer-style branching on inputs.

Rule of thumb: if the GLSL Code node body is five lines that could be three `math.*` nodes, use the math nodes instead. If it's a hash function or a tone-map curve or a four-iteration FBM accumulator, GLSL Code is the right tool.
