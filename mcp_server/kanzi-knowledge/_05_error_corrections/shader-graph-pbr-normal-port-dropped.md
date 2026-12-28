---
title: Error — writing to output.material_output.in_3 (normal) in a PBR graph
description: The PBR Material Output node has an `in_3` (normal, vec3) port that LOOKS authorable but is codegen-rejected — writes are silently dropped because the PBR pipeline computes the normal externally. Normal perturbation is engine-side, not graph-authorable.
tags: [error, shader-graph, pbr, normal, output, in_3, codegen, silent-drop, engine-side]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [normal, in_3, pbr, in_0, in_1, in_2, in_4, in_5]
---
PBR Material Output `in_3` (normal) is codegen-rejected

SYMPTOM
Authoring a PBR shader graph that perturbs the surface normal — procedural normal noise, math-driven bump effect, dynamic normal modulation — by writing into `output.material_output.in_3`:

```json
{ "id": "edge_normal", "sourceNodeId": "<some node>", "sourcePortId": "out_0",
  "targetNodeId": "node_output", "targetPortId": "in_3" }
```

The model loads. The editor accepts the edge. The codegen pipeline runs. **The write is silently dropped** — no error, no warning, no visible effect on the rendered surface.

CORRECTION
Don't write to `output.material_output.in_3`. The port exists in the catalog but is **retained for backward compatibility only** — codegen explicitly skips emission for the `normal` field because the engine computes the surface normal externally via `Normal(tangentSpaceData)`, outside the user's `Material()` function.

For normal-map-style detail, use the **engine-side normal map workflow** instead:
1. Import a normal-map texture as a Kanzi texture resource (already supported by the engine pipeline).
2. Assign it on the material asset (engine handles the sampling and TBN-space transform).

The graph cannot inject a normal into the PBR pipeline today. Procedural normal-noise effects are on the rendering team's roadmap (Maciej Czekoński / Henkka discussions).

PORTS THAT DO WORK on `output.material_output`
| Port | Field | Type | Status |
|---|---|---|---|
| `in_0` | baseColor | vec4 | ✅ |
| `in_1` | metalness | float | ✅ |
| `in_2` | roughness | float | ✅ |
| `in_3` | normal | vec3 | ❌ codegen-rejected — do not use |
| `in_4` | emissive | vec3 | ✅ |
| `in_5` | ambientOcclusion | float | ✅ |

WHY
The port is preserved in the catalog because removing it would break saved graphs from older schema versions. The codegen layer maintains an explicit whitelist (`PBR_ENGINE_FIELDS` in `material-output-ports.ts`) of fields the engine actually accepts assignment from `Material(SurfaceData surface)`, and `normal` is not in that set. The PBR pipeline's normal handling lives in `kanzi/pbr/pbr_brdf.glsl` outside any user-graph reach.

WHEN TO REDIRECT
If the user explicitly wants "noise on the normals" or "procedural bump," tell them: "The graph can't inject a normal into the PBR pipeline today — that's engine-side. The right path is a normal-map texture asset; if you need it animated or procedural, that's a rendering-team request."
