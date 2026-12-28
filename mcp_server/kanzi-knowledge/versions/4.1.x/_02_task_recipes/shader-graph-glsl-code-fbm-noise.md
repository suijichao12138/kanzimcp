---
title: Recipe — FBM noise mask via GLSL Code node
description: Fullscreen shader graph that computes a 5-octave fractional Brownian motion (FBM) noise field inside a `custom.glsl_code` node and uses it as a screen-space mask. Demonstrates GLSL Code with multiple helper functions (hash + value noise + FBM accumulator) and the GLSL ES 3.0 "no built-in noise" workaround.
tags: [shader-graph, recipe, fullscreen, glsl-code, fbm, noise, hash, mask, procedural]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, out_return, in_uv, in_scale, in_time, fullscreen, pbr, hash, fbm, noise, value_noise, node_fbm]
---
FBM noise mask via GLSL Code

A 5-octave fractional Brownian motion noise field generated from a single GLSL Code node. The output is a single float in roughly [0, 1], suitable as a mask, a heightfield, a procedural pattern, or an input to further math.

This is the canonical "multiple helper functions in a GLSL Code node" example. The entry function calls helpers that call helpers; the editor extracts all of them and the codegen emits them at file scope. It's also the canonical "no built-in noise" workaround — GLSL ES 3.0 doesn't provide `noise()`, so we hand-roll a hash and a value-noise function.

WHY GLSL CODE

A 5-octave FBM accumulator with a hand-written hash is 12 lines of math that depends on a loop, mix interpolation, and fract/floor coordinate splitting. The node catalog has no `math.loop`, no value-noise primitive, no fractional Brownian motion. Building this from `math.*` nodes would mean unrolling five iterations of mix-and-multiply by hand — a 50-node graph that's unreadable and hard to retune. A GLSL Code node is the right tool.

GRAPH TYPE: `fullscreen`

No PBR prerequisite — fullscreen graphs don't need a matching MaterialType. The graph renders as a post-FX target.

WORKED EXAMPLE — animated FBM mask

User: "Create a fullscreen shader graph called FbmNoise that shows an animated FBM noise pattern."

Two tool calls:

1. `create_shader_graph(name="FbmNoise")`.
2. `set_shader_graph_model(name="FbmNoise", model_json=<stringified JSON below>)`.

```json
{
  "id": "d6c1e3f5-7b2a-4456-89cd-ef0123456789",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "fullscreen",
    "name": "FbmNoise",
    "description": "5-octave FBM noise mask",
    "createdAt": "2026-05-24T12:00:00Z",
    "lastModifiedAt": "2026-05-24T12:00:00Z"
  },
  "nodes": {
    "node_uv": {
      "id": "node_uv", "type": "builtin.uv", "name": "UV",
      "position": { "x": 100, "y": 200 }, "properties": {}
    },
    "node_time": {
      "id": "node_time", "type": "builtin.time", "name": "Time",
      "position": { "x": 100, "y": 340 }, "properties": {}
    },
    "node_scale": {
      "id": "node_scale", "type": "constants.scalar", "name": "Scale",
      "position": { "x": 100, "y": 440 },
      "properties": { "a": { "type": "number", "value": 6.0 } }
    },
    "node_fbm": {
      "id": "node_fbm", "type": "custom.glsl_code", "name": "FBM",
      "position": { "x": 380, "y": 320 },
      "properties": {
        "glslCode": {
          "type": "string",
          "value": "float hash(vec2 p) {\n  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);\n}\n\nfloat value_noise(vec2 p) {\n  vec2 i = floor(p);\n  vec2 f = fract(p);\n  f = f * f * (3.0 - 2.0 * f);\n  return mix(mix(hash(i),                hash(i + vec2(1.0, 0.0)), f.x),\n             mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);\n}\n\nfloat main(in vec2 uv, in float scale, in float time) {\n  vec2 p = uv * scale + vec2(time * 0.05, time * 0.03);\n  float v = 0.0;\n  float a = 0.5;\n  for (int i = 0; i < 5; i++) {\n    v += a * value_noise(p);\n    p *= 2.0;\n    a *= 0.5;\n  }\n  return v;\n}"
        },
        "functionName": { "type": "string", "value": "Fbm" }
      }
    },
    "node_grey": {
      "id": "node_grey", "type": "constants.color3", "name": "Grey",
      "position": { "x": 700, "y": 480 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 1.0 },
        "b": { "type": "number", "value": 1.0 }
      }
    },
    "node_tint": {
      "id": "node_tint", "type": "math.multiply", "name": "Tint",
      "position": { "x": 900, "y": 400 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.output", "name": "Output",
      "position": { "x": 1140, "y": 400 }, "properties": {}
    }
  },
  "edges": {
    "edge_uv":      { "id": "edge_uv",      "sourceNodeId": "node_uv",    "sourcePortId": "out_0",      "targetNodeId": "node_fbm",    "targetPortId": "in_uv" },
    "edge_scale":   { "id": "edge_scale",   "sourceNodeId": "node_scale", "sourcePortId": "out_0",      "targetNodeId": "node_fbm",    "targetPortId": "in_scale" },
    "edge_time":    { "id": "edge_time",    "sourceNodeId": "node_time",  "sourcePortId": "out_0",      "targetNodeId": "node_fbm",    "targetPortId": "in_time" },
    "edge_tintN":   { "id": "edge_tintN",   "sourceNodeId": "node_fbm",   "sourcePortId": "out_return", "targetNodeId": "node_tint",   "targetPortId": "in_1" },
    "edge_tintC":   { "id": "edge_tintC",   "sourceNodeId": "node_grey",  "sourcePortId": "out_0",      "targetNodeId": "node_tint",   "targetPortId": "in_0" },
    "edge_output":  { "id": "edge_output",  "sourceNodeId": "node_tint",  "sourcePortId": "out_0",      "targetNodeId": "node_output", "targetPortId": "in_0" }
  },
  "parameters": {}
}
```

PORTS PRODUCED BY THE GLSL CODE NODE

The source contains three functions: `hash`, `value_noise`, `main`. Multi-function source → the entry must be named `main`. `main` is `float main(in vec2 uv, in float scale, in float time)`, producing:
- `in_uv` (vec2) — input
- `in_scale` (float) — input
- `in_time` (float) — input
- `out_return` (float) — output (non-void return)

`hash` and `value_noise` are extracted as file-scope helpers; they don't create ports.

GLSL CODE — LINE BY LINE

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

float main(in vec2 uv, in float scale, in float time) {
  vec2 p = uv * scale + vec2(time * 0.05, time * 0.03);
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 5; i++) {
    v += a * value_noise(p);
    p *= 2.0;
    a *= 0.5;
  }
  return v;
}
```

- `hash` is a standard sin-based PRNG over `vec2` — fast, good enough for non-cryptographic noise. The magic constants `127.1`, `311.7`, `43758.5453` come from the iq/Shadertoy community; they're chosen to avoid visible aliasing at common scales.
- `value_noise` is the classic 4-tap quintic-interpolated value noise: sample hash at the four lattice corners, bicubic-blend with a smoothstep-like easing.
- `main` is the FBM accumulator: five octaves, each doubling frequency and halving amplitude. The output range is roughly [0, 1] (sum of `0.5 + 0.25 + 0.125 + ... ≈ 0.96875`).
- The time-offset `vec2(time * 0.05, time * 0.03)` gives the field a slow diagonal drift — looks like animated clouds.

WHY MULTIPLE FUNCTIONS WORK

Three functions in the source → the entry must be named `main` (otherwise the editor reports "multiple functions but no main()"). `hash` and `value_noise` aren't entries; they're helpers — referenced from `main`, defined alongside it. The editor extracts all three; the codegen emits all three at file scope, then calls the renamed `main` (now `BlockGlslCode_<safeId>`) from the assembled shader's body.

VARIATIONS

**These are edits to the existing `node_fbm` node's `glslCode` property, not new GLSL Code nodes.** When the user asks to "switch this to ridged" / "turn it into turbulence" / "make it warped," the correct response is `list_shader_graphs` → mutate the existing node's `properties.glslCode.value` → `update_shader_graph`. Do NOT add a parallel node — that leaves the original node orphaned, confuses the graph, and doubles compile cost. See `glsl-code-node-rules` MODIFYING AN EXISTING GLSL CODE NODE for the general pattern.

- **Turbulence (absolute-valued noise).** In the `main` body, replace `v += a * value_noise(p);` with `v += a * abs(value_noise(p) * 2.0 - 1.0);` — gives a wispy, billowy look (Perlin's classic "turbulence" function).
- **Ridged FBM.** In the `main` body, replace `v += a * value_noise(p);` with `v += a * (1.0 - abs(value_noise(p) * 2.0 - 1.0));` — produces sharp ridges, useful for mountain-silhouette masks.
- **Domain warping.** Compute one FBM result and use it to perturb the UV of a second FBM call: `vec2 warp = vec2(main(uv, 4.0, time), main(uv + 0.5, 4.0, time));` then `return main(uv + warp * 0.3, scale, time);` (requires extracting the FBM body into a separate function to avoid recursion — value_noise can be called from main, but main can't call itself). Still a single GLSL Code node — restructure the source inside `node_fbm.glslCode`, don't add a second node.
- **Drive a PBR roughness / emissive instead of fullscreen color.** Change `graphType` to `pbr`, swap the output node to `output.material_output`, and wire `node_fbm.out_return` into `in_2` (roughness) or `in_4` (emissive). Requires the PBR prerequisite chain — see `shader-graph-workflow`.

CAVEATS

- **The output is roughly [0, 1] but not exactly bounded.** Sum-of-half-amplitudes converges to 1 only as octaves → ∞. The 5-octave version maxes around 0.97; if you need a strict [0, 1] range, divide by `(1.0 - pow(0.5, 5.0)) / 0.5 ≈ 0.96875` or apply `clamp(v, 0.0, 1.0)`.
- **Sin-based hash has weak distribution at small UV scales.** If the user reports "banding" or "stripes" at low scale values, the sin-based hash is showing periodicity. Increase scale, or swap to a different hash (e.g. `fract(dot(p, vec2(0.0613, 0.7253))) * 51.7182`).
- **The 5-iteration loop has a constant bound (`i < 5`) — this is intentional.** GLSL ES 3.0 forbids loops with non-constant bounds. Don't change `5` to a uniform; if you want user-tunable octaves, hard-code a maximum and break early.
- **`builtin.time` is stuck at 0 unless Studio Preview is playing.** See `shader-graph-time-driven-effects-need-nonzero-t0`. At `t = 0` the FBM is static — looks correct but not animated.
