---
title: Recipe — Beckmann distribution via GLSL Code node
description: PBR shader graph that evaluates the Beckmann microfacet distribution function inside a `custom.glsl_code` node and drives the result into the PBR emissive output. Demonstrates the GLSL-Code-with-helper pattern, viewing-angle input, and connecting math-graph nodes into a GLSL Code node.
tags: [shader-graph, recipe, pbr, glsl-code, beckmann, microfacet, distribution, roughness]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, in_return, out_return, in_, in_NdotH, in_roughness, out_grazing, node_roughness_const, pbr, beckmann, roughness, m2, NdotH2]
---
Beckmann distribution as a GLSL Code node

A microfacet-distribution function — `D(N·H, m) = exp((N·H² − 1) / (m² · N·H²)) / (π · m² · N·H⁴)` — that takes a half-vector dot product and a roughness scalar and produces a sharpness scalar. Classic component in physically-based BRDFs.

This recipe runs the Beckmann formula inside a single `custom.glsl_code` node, takes the math-graph output of `N·V` as the half-vector stand-in (since the shader graph has no light direction — see `shader-graph-no-light-direction-node`), and writes the Beckmann value into the emissive port so the effect is visible without a full BRDF chain.

WHY THIS RECIPE EXISTS

Beckmann's exp / division chain is awkward to express with `math.*` nodes (no `math.exp`; the constant `π` would be a literal `constants.scalar`). A four-line GLSL function is cleaner and self-documenting. This is the canonical use case for `custom.glsl_code`: a few lines of math that don't compose well from the node catalog.

GRAPH TYPE: `pbr`

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

WORKED EXAMPLE — Beckmann-driven specular glow

User: "Add a Beckmann distribution function to a PBR shader graph called BeckmannGlow."

Two tool calls (after the PBR prerequisite chain):

1. `create_shader_graph(name="BeckmannGlow")`.
2. `set_shader_graph_model(name="BeckmannGlow", model_json=<stringified JSON below>)`.

```json
{
  "id": "f8a1c2d3-4e5f-6789-abcd-ef0123456789",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "BeckmannGlow",
    "description": "Beckmann microfacet distribution driving emissive",
    "createdAt": "2026-05-24T12:00:00Z",
    "lastModifiedAt": "2026-05-24T12:00:00Z"
  },
  "nodes": {
    "node_basecolor": {
      "id": "node_basecolor", "type": "constants.color4", "name": "Base",
      "position": { "x": 100, "y": 200 },
      "properties": {
        "r": { "type": "number", "value": 0.05 },
        "g": { "type": "number", "value": 0.05 },
        "b": { "type": "number", "value": 0.08 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_roughness_const": {
      "id": "node_roughness_const", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 100, "y": 340 },
      "properties": { "a": { "type": "number", "value": 0.25 } }
    },
    "node_normal": {
      "id": "node_normal", "type": "material.normal", "name": "Normal",
      "position": { "x": 100, "y": 460 }, "properties": {}
    },
    "node_viewdir": {
      "id": "node_viewdir", "type": "material.viewdir", "name": "View Direction",
      "position": { "x": 100, "y": 560 }, "properties": {}
    },
    "node_ndotv": {
      "id": "node_ndotv", "type": "math.dot", "name": "N dot V",
      "position": { "x": 340, "y": 510 }, "properties": {}
    },
    "node_abs": {
      "id": "node_abs", "type": "math.abs", "name": "Abs",
      "position": { "x": 520, "y": 510 }, "properties": {}
    },
    "node_beckmann": {
      "id": "node_beckmann", "type": "custom.glsl_code", "name": "Beckmann",
      "position": { "x": 720, "y": 480 },
      "properties": {
        "glslCode": {
          "type": "string",
          "value": "float beckmann(in float NdotH, in float roughness) {\n  float m2 = max(roughness * roughness, 0.0001);\n  float NdotH2 = max(NdotH * NdotH, 0.0001);\n  float exponent = (NdotH2 - 1.0) / (m2 * NdotH2);\n  return exp(exponent) / (3.14159265 * m2 * NdotH2 * NdotH2);\n}"
        },
        "functionName": { "type": "string", "value": "Beckmann" }
      }
    },
    "node_tint": {
      "id": "node_tint", "type": "constants.color3", "name": "Tint",
      "position": { "x": 720, "y": 660 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 0.85 },
        "b": { "type": "number", "value": 0.5 }
      }
    },
    "node_emissive": {
      "id": "node_emissive", "type": "math.multiply", "name": "Emissive",
      "position": { "x": 940, "y": 600 }, "properties": {}
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 1180, "y": 380 }, "properties": {}
    }
  },
  "edges": {
    "edge_base":     { "id": "edge_base",     "sourceNodeId": "node_basecolor",      "sourcePortId": "out_0",      "targetNodeId": "node_output",   "targetPortId": "in_0" },
    "edge_rough":    { "id": "edge_rough",    "sourceNodeId": "node_roughness_const","sourcePortId": "out_0",      "targetNodeId": "node_output",   "targetPortId": "in_2" },
    "edge_n":        { "id": "edge_n",        "sourceNodeId": "node_normal",         "sourcePortId": "out_0",      "targetNodeId": "node_ndotv",    "targetPortId": "in_0" },
    "edge_v":        { "id": "edge_v",        "sourceNodeId": "node_viewdir",        "sourcePortId": "out_0",      "targetNodeId": "node_ndotv",    "targetPortId": "in_1" },
    "edge_abs":      { "id": "edge_abs",      "sourceNodeId": "node_ndotv",          "sourcePortId": "out_0",      "targetNodeId": "node_abs",      "targetPortId": "in_0" },
    "edge_nh":       { "id": "edge_nh",       "sourceNodeId": "node_abs",            "sourcePortId": "out_0",      "targetNodeId": "node_beckmann", "targetPortId": "in_NdotH" },
    "edge_rough_bk": { "id": "edge_rough_bk", "sourceNodeId": "node_roughness_const","sourcePortId": "out_0",      "targetNodeId": "node_beckmann", "targetPortId": "in_roughness" },
    "edge_bk_tint":  { "id": "edge_bk_tint",  "sourceNodeId": "node_beckmann",       "sourcePortId": "out_return", "targetNodeId": "node_emissive", "targetPortId": "in_1" },
    "edge_tint_em":  { "id": "edge_tint_em",  "sourceNodeId": "node_tint",           "sourcePortId": "out_0",      "targetNodeId": "node_emissive", "targetPortId": "in_0" },
    "edge_emit":     { "id": "edge_emit",     "sourceNodeId": "node_emissive",       "sourcePortId": "out_0",      "targetNodeId": "node_output",   "targetPortId": "in_4" }
  },
  "parameters": {}
}
```

PORTS PRODUCED BY THE GLSL CODE NODE

The `glslCode` value defines `float beckmann(in float NdotH, in float roughness)`. The editor parses this and produces:
- `in_NdotH` (float) — input port
- `in_roughness` (float) — input port
- `out_return` (float) — output port (from non-void return type)

The edges above wire `node_abs.out_0` → `node_beckmann.in_NdotH` and `node_roughness_const.out_0` → `node_beckmann.in_roughness`, and consume the return via `node_beckmann.out_return`.

WHY IT WORKS

- `material.normal` and `material.viewdir` are PBR-only context inputs. `math.dot(N, V)` is large near 1 when looking straight at the surface, near 0 at grazing angles. `math.abs` canonicalises the convention (the engine's `viewDir` points camera → surface, so N·V is negative on front faces).
- The Beckmann formula gives a sharp, narrow lobe for low roughness and a broad, dim lobe for high roughness. `max(roughness² , 0.0001)` and `max(NdotH² , 0.0001)` guard against division-by-zero and `exp` blowing up.
- The result is multiplied by a warm tint and written into the PBR emissive port (`output.material_output.in_4`) so the user can see the distribution as a glow without needing a full BRDF wired up.

GLSL CODE — LINE BY LINE

```glsl
float beckmann(in float NdotH, in float roughness) {
  float m2 = max(roughness * roughness, 0.0001);
  float NdotH2 = max(NdotH * NdotH, 0.0001);
  float exponent = (NdotH2 - 1.0) / (m2 * NdotH2);
  return exp(exponent) / (3.14159265 * m2 * NdotH2 * NdotH2);
}
```

- Single function in the source → that function is the entry. No need to name it `main`. Name it descriptively.
- Both parameters are `in float` → produce `in_NdotH` and `in_roughness` input ports (port IDs prefix with `in_`).
- Return type is `float` (non-void) → produces an `out_return` output port. Edges consume it via `sourcePortId: "out_return"`.
- No banned constructs: no `#version`, no `#define`, no `uniform`, no Shadertoy globals.

VARIATIONS

- **Roughness as a parameter.** Promote `node_roughness_const` to a parameter (see `shader-graph-workflow` parameter promotion) so the user can tune it from the Properties panel without re-editing the graph.
- **Multi-output Beckmann lobe family.** Add a second `out float beckmann_grazing` parameter to the function that computes a separate distribution for grazing-angle highlights. The signature `void beckmann(in float NdotH, in float roughness, out float D, out float grazing)` produces three ports: `in_NdotH`, `in_roughness`, `out_D`, `out_grazing` (no `out_return` since the return is `void`).
- **Use the result as `roughness` instead of emissive.** Wire the Beckmann return into `output.material_output.in_2` (roughness port) for an angle-dependent roughness — surfaces look smoother edge-on, rougher head-on. Not physically meaningful but a quick visual demo.

CAVEATS

- **The fresnel rim recipe gets you 80% of this visually.** If the user wants "view-dependent edge glow," `shader-graph-fresnel-rim` is simpler and uses only standard nodes. Use Beckmann via GLSL Code when the user explicitly asks for the BRDF math (and may want to extend with Smith G-term, Schlick fresnel, etc.).
- **Test on a curved surface.** Same caveat as fresnel: a flat Plane viewed head-on gives `NdotH ≈ 1` everywhere, so the Beckmann lobe is constant across the surface. Use a Sphere or imported curved mesh.
- **The shader graph has no real light direction.** This recipe uses `N · V` as a stand-in for `N · H`, which is fine for a visual demo but not physically correct. A real Beckmann distribution needs the half-vector between view and light, and the shader graph can't access the light direction today. See `shader-graph-no-light-direction-node`.
