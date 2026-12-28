---
title: Recipe — cheap subsurface scattering via GLSL Code node
description: PBR shader graph that approximates subsurface scattering with a view-angle-dependent emissive contribution computed in a `custom.glsl_code` node. Exposes a `thickness` input so the user can tune the SSS strength. Demonstrates multi-input GLSL Code, vec3 in/out, and the no-light-direction workaround.
tags: [shader-graph, recipe, pbr, glsl-code, sss, subsurface-scattering, thickness, fresnel]
source: [plugin, curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [id, version, out_0, in_0, in_1, in_2, in_4, out_return, in_normal, in_viewDir, in_thickness, in_sssColor, pbr, NdotV, thickness]
---
Cheap subsurface scattering with exposed `thickness` port

A faked SSS effect — the surface appears to glow from within when viewed at grazing angles, gated by a user-tunable `thickness` value. Useful for skin, wax, jade, leaves, thin plastic, and any material where light "should" pass through the surface.

This is _not_ a real SSS — there's no actual light transport. We approximate the effect with `pow(1 − |N · V|, spread) × thickness × sssColor` and write it into the PBR emissive port. The intuition: grazing angles see "more material" laterally, so more scattered light reaches the camera.

WHY GLSL CODE

The chain — dot product, abs, one-minus, power, two multiplications — could be built from `math.*` nodes, but expressing the SSS approximation as a single named function keeps the user's intent visible in the graph ("this node computes SSS") and lets the recipe expose just two semantic inputs: `thickness` and `sssColor`. Cleaner than a six-node math chain.

GRAPH TYPE: `pbr`

> **PBR PREREQUISITE — DO NOT SKIP.** Before `create_shader_graph`, you MUST have a `PhysicallyBased`-derived MaterialType in the project **renamed to match the graph name**. Without this, the editor reports "PBR auto-wire requires Material Type 'X' to already exist" and produces no usable material. **Two branches depending on project state:** (A) Fresh project: `create_material("PhysicallyBased")` → `set_property(target_kind='resource', ...)` rename MaterialType → `set_property(target_kind='resource', ...)` rename Material instance to `<GraphName>Material`. (B) PhysicallyBased already exists (returns "already exists"): `duplicate_resource(resource_name="PhysicallyBased", resource_type="material type", new_name="<GraphName>")` → `set_property(target_kind='resource', ...)` rename the duplicated Material instance (typically named `PhysicallyBased_1Material`) to `<GraphName>Material`. **The Material-instance rename is REQUIRED, not optional** — Studio's cascade only renames shader files, not the Material instance. See `shader-graph-workflow` PBR PREREQUISITE for the full chain with both branches.

WORKED EXAMPLE — waxy SSS

User: "Make a PBR shader graph called WaxySSS with subsurface scattering, expose thickness as a port."

Two tool calls (after the PBR prerequisite chain):

1. `create_shader_graph(name="WaxySSS")`.
2. `set_shader_graph_model(name="WaxySSS", model_json=<stringified JSON below>)`.

```json
{
  "id": "e7b2d4f6-8c3a-4567-9abc-def012345678",
  "version": 1,
  "metadata": {
    "schemaVersion": "2.1.0",
    "graphType": "pbr",
    "name": "WaxySSS",
    "description": "View-angle-dependent fake SSS with thickness control",
    "createdAt": "2026-05-24T12:00:00Z",
    "lastModifiedAt": "2026-05-24T12:00:00Z"
  },
  "nodes": {
    "node_basecolor": {
      "id": "node_basecolor", "type": "constants.color4", "name": "Base",
      "position": { "x": 100, "y": 200 },
      "properties": {
        "r": { "type": "number", "value": 0.95 },
        "g": { "type": "number", "value": 0.88 },
        "b": { "type": "number", "value": 0.72 },
        "a": { "type": "number", "value": 1.0 }
      }
    },
    "node_roughness": {
      "id": "node_roughness", "type": "constants.scalar", "name": "Roughness",
      "position": { "x": 100, "y": 340 },
      "properties": { "a": { "type": "number", "value": 0.55 } }
    },
    "node_normal": {
      "id": "node_normal", "type": "material.normal", "name": "Normal",
      "position": { "x": 100, "y": 460 }, "properties": {}
    },
    "node_viewdir": {
      "id": "node_viewdir", "type": "material.viewdir", "name": "View Direction",
      "position": { "x": 100, "y": 560 }, "properties": {}
    },
    "node_thickness": {
      "id": "node_thickness", "type": "constants.scalar", "name": "Thickness",
      "position": { "x": 100, "y": 680 },
      "properties": { "a": { "type": "number", "value": 0.6 } }
    },
    "node_sss_color": {
      "id": "node_sss_color", "type": "constants.color3", "name": "SSS Color",
      "position": { "x": 100, "y": 800 },
      "properties": {
        "r": { "type": "number", "value": 1.0 },
        "g": { "type": "number", "value": 0.35 },
        "b": { "type": "number", "value": 0.2 }
      }
    },
    "node_sss": {
      "id": "node_sss", "type": "custom.glsl_code", "name": "Subsurface",
      "position": { "x": 400, "y": 540 },
      "properties": {
        "glslCode": {
          "type": "string",
          "value": "vec3 fakeSSS(in vec3 normal, in vec3 viewDir, in float thickness, in vec3 sssColor) {\n  vec3 n = normalize(normal);\n  vec3 v = normalize(viewDir);\n  float NdotV = abs(dot(n, v));\n  float scatter = pow(1.0 - NdotV, 3.0);\n  return sssColor * scatter * thickness;\n}"
        },
        "functionName": { "type": "string", "value": "FakeSSS" }
      }
    },
    "node_output": {
      "id": "node_output", "type": "output.material_output", "name": "Material Output",
      "position": { "x": 760, "y": 380 }, "properties": {}
    }
  },
  "edges": {
    "edge_base":   { "id": "edge_base",   "sourceNodeId": "node_basecolor",  "sourcePortId": "out_0",      "targetNodeId": "node_output", "targetPortId": "in_0" },
    "edge_rough":  { "id": "edge_rough",  "sourceNodeId": "node_roughness",  "sourcePortId": "out_0",      "targetNodeId": "node_output", "targetPortId": "in_2" },
    "edge_n":      { "id": "edge_n",      "sourceNodeId": "node_normal",     "sourcePortId": "out_0",      "targetNodeId": "node_sss",    "targetPortId": "in_normal" },
    "edge_v":      { "id": "edge_v",      "sourceNodeId": "node_viewdir",    "sourcePortId": "out_0",      "targetNodeId": "node_sss",    "targetPortId": "in_viewDir" },
    "edge_t":      { "id": "edge_t",      "sourceNodeId": "node_thickness",  "sourcePortId": "out_0",      "targetNodeId": "node_sss",    "targetPortId": "in_thickness" },
    "edge_color":  { "id": "edge_color",  "sourceNodeId": "node_sss_color",  "sourcePortId": "out_0",      "targetNodeId": "node_sss",    "targetPortId": "in_sssColor" },
    "edge_emit":   { "id": "edge_emit",   "sourceNodeId": "node_sss",        "sourcePortId": "out_return", "targetNodeId": "node_output", "targetPortId": "in_4" }
  },
  "parameters": {}
}
```

PORTS PRODUCED BY THE GLSL CODE NODE

`vec3 fakeSSS(in vec3 normal, in vec3 viewDir, in float thickness, in vec3 sssColor)` produces:
- `in_normal` (vec3) — input
- `in_viewDir` (vec3) — input
- `in_thickness` (float) — input
- `in_sssColor` (vec3) — input
- `out_return` (vec3) — output (from non-void return)

GLSL CODE — LINE BY LINE

```glsl
vec3 fakeSSS(in vec3 normal, in vec3 viewDir, in float thickness, in vec3 sssColor) {
  vec3 n = normalize(normal);
  vec3 v = normalize(viewDir);
  float NdotV = abs(dot(n, v));
  float scatter = pow(1.0 - NdotV, 3.0);
  return sssColor * scatter * thickness;
}
```

- `normalize` defends against the input vectors arriving non-unit (they normally are, but the math node graph could have introduced scaling).
- `abs(dot(n, v))` canonicalises the convention (engine `viewDir` points camera → surface, so N · V is negative on front faces).
- `pow(1 - NdotV, 3.0)` is a fresnel-like falloff curve: bright at grazing angles, dark head-on. Exponent 3 is a moderate falloff; raise for thinner SSS rim, lower for softer falloff.
- Multiply by `thickness` (the user-tunable scalar) and the `sssColor` for the final emissive vec3.

WHY IT WORKS

- True SSS scatters light through the volume of the material. We can't do that in a fragment shader without a backside thickness map or screen-space approximation.
- The cheap fake: surfaces edge-on to the camera have more material between the front face and any internal light source, so more light scatters laterally and "leaks" toward the camera. `pow(1 − |N · V|, k)` captures the grazing-angle dependence; `thickness` scales it; `sssColor` colors it (typically red for skin, yellow-orange for wax, green for leaves, blue-green for jade).
- The result is written into the PBR emissive port — it shows as a self-illuminated boost that's strongest at silhouettes.

VARIATIONS

- **Per-surface thickness map.** Replace the `constants.scalar` thickness node with a `texture.texture` node sampled by UVs, so different parts of the surface scatter more or less. Wire `texture.out_0.x` → `node_sss.in_thickness`.
- **Time-pulsed SSS.** Multiply the thickness input by `0.5 + 0.5 * sin(builtin.time.x * freq)` before the GLSL Code node, for a pulsing translucency effect (good for magic stones, jellyfish).
- **Two-tone SSS.** Add a second color input (`in vec3 deepColor`) and `mix` between `sssColor` and `deepColor` based on `NdotV` — picks up "deeper scatter is redder" intuition for skin.

CAVEATS

- **Visible only on curved geometry.** Same caveat as fresnel: on a flat Plane facing the camera, `|N · V| ≈ 1` everywhere, the falloff term is 0, and the SSS contribution vanishes. Test on a Sphere, Torus, or imported mesh.
- **Not physically correct.** This approximation has no light direction (the shader graph has no `material.lightdir` — see `shader-graph-no-light-direction-node`) and doesn't model actual subsurface light transport. It reads "SSS-ish" because of the grazing-angle bias, not because of correct physics. Fine for art direction; not fine for a renderer that compares against a reference.
- **The `thickness` port silently zero-defaults if unconnected.** Disconnected input ports on a GLSL Code node become `0.0` at codegen — the SSS contribution vanishes entirely. Always wire the thickness input (to a constant, parameter, or texture sample) even if the value is just `1.0`.
