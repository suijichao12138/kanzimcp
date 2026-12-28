---
title: Recipe — plan a transparent car shell effect
description: Workflow for creating a transparent vehicle shell without breaking opaque body, glass, reflection, or functional part routing.
tags: [recipe, transparent, car-shell, vehicle, glass, material, render-pass, tag, object-source, pbr]
---
Transparent Car Shell Effect

WHEN TO USE
Use this when the user asks for a transparent car body, translucent shell, x-ray car look, or ghost body.

CORE RULE
A transparent shell is both a material problem and a render routing problem. Do not only change material opacity. Verify that the transparent nodes are routed through the transparent pass and do not pollute the opaque pass.

WORKFLOW
  1. Inspect the vehicle function contract before editing. Identify body, glass, interior, wheels, lights, and functional door nodes.
  2. Decide whether the shell is:
        - the real body material becoming translucent, or
        - an additional duplicate shell overlay.
  3. Use PBR or glass-like material settings appropriate for translucency.
  4. Add or verify transparent routing:
        - shell/window nodes should carry the Transparent tag when routed as transparent objects.
        - opaque body nodes should not accidentally carry Transparent or Windows tags.
        - Draw Transparent should render the Object Source intended for transparent objects.
  5. Keep interior and lights separate. A transparent body should not merge wheels, doors, seats, or lamps into one mesh.
  6. Verify the readback:
        - material opacity / blend-related properties
        - node tags
        - Object Source include/exclude rules
        - Draw Transparent Object Source

COMMON PITFALLS
  - Setting opacity but leaving the node in the opaque pass.
  - Tagging the entire car root as Transparent and making wheels/interior sort incorrectly.
  - Replacing the functional car with a single transparent mesh and losing door/light state machines.
  - Claiming the look is correct without a Preview screenshot.

LIMITATION
The plugin can inspect and set properties, materials, tags, and render pass references. It cannot prove visual quality without Preview or screenshot evidence.
