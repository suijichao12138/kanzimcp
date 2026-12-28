---
title: Error — `type: "color"` parameter backed by `constants.color3` produces vec4→vec3 GLSL compile error
description: A shader-graph parameter declared with `type: "color"` always emits a vec4 uniform in codegen. Pairing it with `nodeTypeId: "constants.color3"` (a vec3-typed node) makes the generated shader assign that vec4 uniform to a vec3 variable, which GLSL rejects with "cannot convert from 4-component vector of float to 3-component vector of float". Always use `constants.color4` as the backing node for `type: "color"` parameters; if the consumer needs vec3, slice `.rgb` inside the consumer instead.
tags: [error, shader-graph, parameter, color, color3, color4, glsl, codegen, vec4-to-vec3]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [r, g, b, a, type, color, color3, color4, out_0, in_0, const_, u_, parameters]
---
`type: "color"` parameter MUST be backed by `constants.color4`

SYMPTOM
`update_shader_graph` (action='set') succeeds. The editor accepts the model, renders the graph on the canvas, and triggers codegen. The generated `.frag.glsl` is written. Shader compilation then fails with:

```
<Graph>.frag.glsl: Line <N>: '=': cannot convert from 'uniform mediump 4-component vector of float' to 'temp mediump 3-component vector of float'
<Graph>.frag.glsl: Line <N>: '': compilation termination
<Graph>.frag.glsl: ERROR 2 compilation errors. No code generated.
```

…and the JSON has one or more parameters of `type: "color"` whose `nodeTypeId` is `constants.color3`:

```json
"param_baseCellColor": {
  "id":   "param_baseCellColor",
  "type": "color",
  "defaultValue": { "type": "color", "value": [0.0, 0.8, 1.0, 1.0] },
  "nodeTypeId":   "constants.color3",     // ← the problem
  "uniformName":  "u_baseCellColor"
}
```

WHY THIS HAPPENS
The codegen has two independent mechanisms:

1. **Uniform emission** is driven by the parameter's outer `type`. For `type: "color"`, the codegen always emits `uniform vec4 u_<name>;` — the value carries an alpha channel, even when the user only cares about RGB.

2. **Node output port typing** is driven by the catalog metadata for the `nodeTypeId`. For `constants.color3`, `out_0` is typed `vec3`; for `constants.color4`, `out_0` is typed `vec4`.

The codegen wires them together as `<port-type> <local-var> = u_<name>;`. With `constants.color3` + `type: "color"`, that line becomes `vec3 const_<n>_out_0 = u_<name>;` where `u_<name>` is `vec4`. GLSL does not auto-narrow — the assignment is rejected and the shader fails to compile.

There is no editor-side or host-side validation that flags the mismatch before codegen. `update_shader_graph` (action='validate') does not catch it (structural validation only). The error surfaces in the shader compiler's output stream.

CORRECTION

**Rule: `type: "color"` parameters must use `nodeTypeId: "constants.color4"`.** Always.

```json
"param_baseCellColor": {
  "id":   "param_baseCellColor",
  "type": "color",
  "defaultValue": { "type": "color", "value": [0.0, 0.8, 1.0, 1.0] },
  "nodeTypeId":   "constants.color4",     // ← fixed
  "uniformName":  "u_baseCellColor"
}
```

The backing `constants.color4` node has properties `r/g/b/a` (each `{ "type": "number", "value": ... }`); set the `a` component to `1.0` if the user only specified RGB. The output port `out_0` is `vec4`, matching the vec4 uniform — codegen produces `vec4 const_<n>_out_0 = u_<name>;`, which compiles.

CONSUMER-SIDE — VEC3 INPUTS

When the downstream consumer (typically a `custom.glsl_code` function) operates on 3-channel color values, **do not** try to "fix" the type at the source by switching to `constants.color3`. Fix it at the consumer:

- Declare the GLSL function parameter as `in vec4 baseCellColor` (not `in vec3 baseCellColor`).
- Slice with `.rgb` inside the function body: `vec3 finalColor = baseCellColor.rgb * edgeMask;`.

This keeps the source-side typing consistent with the codegen's vec4-uniform contract for `type: "color"` parameters while giving the GLSL author the vec3 they want to work with.

If the consumer is a standard node (e.g., `math.lerp` on two colors), no swizzle is needed — `math.*` ops accept vec4 directly and produce vec4 output. The "vec3 in the function signature" pattern is specifically a `custom.glsl_code` consideration.

WHEN `constants.color3` IS APPROPRIATE
`constants.color3` is still valid as a NODE type — use it for any color that is **not** promoted to a parameter:

- An inline color constant that the user is not expected to tweak in the Properties panel.
- A `parameterBinding`-less color node feeding a math chain or material output port.

The vec4 uniform problem only arises through the **parameter** binding path. Standalone `constants.color3` nodes work fine.

DETECTION CUE
If the editor reports `compilation errors in graph` with a `cannot convert from 4-component vector of float to 3-component vector of float` message after a `update_shader_graph` (action='set') that previously passed `update_shader_graph` (action='validate'), walk the model's `parameters` block looking for any entry with `type: "color"` paired with `nodeTypeId: "constants.color3"`. Fix the `nodeTypeId` to `constants.color4`, add an `a: 1.0` property to the corresponding constants node, and rewrite the model. The graph is reusable; only the parameter and its backing node need patching.
