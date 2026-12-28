---
title: Shader Graph — what is and isn't authorable today
description: Effect categories that cannot be expressed in the ShaderGraphModel JSON alone — normal perturbation, light-direction-dependent shading, scene-color compositing, real transparency. Safety rail for AI-driven graph authoring.
tags: [shader-graph, limitations, scope, boundaries, normals, lighting, render-passes]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [pbr, normal, tangent, alpha, color]
---
Shader Graph authoring boundaries

The graph editor's node catalog is good for surface-shading effects driven by UV, time, textures, world position, and view direction. A few categories of effects look graph-shaped but live in other layers of the pipeline. Authoring them with shader-graph tools either silently produces a model the engine ignores, or requires a node that doesn't exist. Recognise them up front and tell the user where the effect actually belongs.

NOT AUTHORABLE — recognise and redirect

1. **Normal perturbation** — procedural noise on the surface normal, bump-style detail driven by math nodes, dynamic normal modulation.
   - The `output.material_output.in_3` (normal) port exists in the catalog but is **codegen-rejected**: the PBR pipeline computes the normal externally via `Normal(tangentSpaceData)`, outside the user's `Material()` function. Writes are silently dropped.
   - Authoring this won't error. The model loads, the editor accepts it, and the effect simply doesn't appear. Easy to misdiagnose.
   - **Where it lives instead:** engine-side. Normal maps via `texture.normalmap` (a normal-map _texture asset_ assigned to the material, sampled by the engine pipeline). Procedural normal perturbation is on the rendering team's roadmap (Maciej / Henkka discussion) — not graph-authorable today.

2. **Light-direction-dependent shading** — cel-shading (NdotL stepped at thresholds), custom lambertian, toon ramps based on light vector, rim light driven by light-direction (not view-direction).
   - No `material.lightdir` node exists in the catalog. The standard fresnel/rim pattern using `material.viewdir` is fine — that's view-dependent, not light-dependent.
   - **Where it lives instead:** rendering-team concern. View-dependent approximations (fresnel rim) cover many "cel-shaded" requests visually but aren't physically equivalent to NdotL ramps.

3. **Scene-color compositing in fullscreen graphs** — vignette _over_ rendered scene, post-process tone mapping that reads the prior color, blurs that sample neighbouring pixels.
   - `output.output` in a fullscreen graph emits a color; it does **not** receive a scene-color input. Fullscreen graphs author the final color, they don't read what was there.
   - **Where it lives instead:** render passes. A fullscreen graph that needs to composite over an existing render belongs in a render pass where the scene buffer is an explicit input. Tell the user "this needs a render pass, not a shader graph."
   - Authorable variants: vignette as a **standalone mask shape** (radial fade-to-black on top of a black background) works fine in a fullscreen graph but isn't a true vignette over scene content.

4. **Real transparency / refraction** — glass with see-through, depth-aware refraction, frosted glass with blur of what's behind.
   - The graph can compute an alpha value; the engine's blend state for that material is configured elsewhere (material type settings, render pass).
   - **Where it lives instead:** "glass _look_" via low roughness + emissive fresnel works as a shader graph. Actual see-through transparency requires engine blend configuration in addition to the alpha output.

AUTHORABLE, with caveats

| Effect | Approach | Caveat |
|---|---|---|
| Emissive glow (constant) | PBR: drive `output.material_output.in_4` with a color. Fullscreen: drive `output.output.in_0` with the color. | Works as documented. |
| Emissive glow (time-pulsing) | PBR: emissive ← color × `0.5 + 0.5 * sin(time * freq)`. | Works as documented. Bias the chain around a non-zero midpoint so the t=0 evaluation reads visibly the first frame — see `shader-graph-time-driven-effects-need-nonzero-t0`. |
| Fresnel rim | `math.dot(material.normal, material.viewdir)` → `1-x` → `math.power(x, exp)` → multiply emissive color. | View-dependent only. Not the same as light-direction rim. |
| UV scroll on texture | `builtin.time` → multiply by speed vec2 → add to `builtin.uv` → `texture.texture.in_0`. | Works as documented. Preview must be playing for the scroll to animate; at t=0 the texture is at default UVs. |
| Procedural patterns (stripes, checker) | Math from `builtin.uv` to a vec4 color → output. | Works as documented. |
| Glass-look | PBR: low roughness, optional emissive fresnel, optional alpha computation. | Not see-through without engine blend state. |
| Vignette shape | Fullscreen: radial distance from UV (0.5, 0.5) → smooth threshold → vec4 → output. | Standalone mask only — no composite over scene. |

HOW TO RESPOND WHEN ASKED FOR A NON-AUTHORABLE EFFECT

Don't generate JSON for it. Tell the user:
1. What graph-authoring _can_ approximate (e.g., view-dependent fresnel for cel-shading requests).
2. Where the real effect lives (engine pipeline, render pass, blend state).
3. Whether it's a known gap on the rendering team's roadmap.

This avoids the failure mode where you author a model that loads silently, the user opens the editor, and the effect doesn't appear with no error to point at.
