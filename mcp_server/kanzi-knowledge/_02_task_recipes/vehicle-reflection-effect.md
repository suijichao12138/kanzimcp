---
title: Recipe — add or review a vehicle reflection effect
description: Workflow for planning a car reflection while preserving the existing RenderPass, Object Source, and Tag routing.
tags: [recipe, vehicle, car, reflection, render-pass, object-source, tag, material, floor, shadow]
---
Vehicle Reflection Effect

WHEN TO USE
Use this when the user asks to add a reflection, mirror floor, or car shadow/reflection route.

CORE RULE
Reflection is not a single material switch. First identify whether the project already has a reflection pass, a reflected car subtree, a floor material trick, or a cubemap/environment reflection setup.

WORKFLOW
  1. Query render pass knowledge and inspect the active render pipeline.
  2. Look for existing reflection concepts:
        - nodes named Car_Reflection, Reflection, Shadow, Mirror, Floor
        - Object Sources named Car Shadow, Reflection, Mirror, Floor
        - Tags named Reflection, CarShadow, Ground
        - Draw Reflection or Draw Objects With Material passes
  3. Pick the smallest compatible implementation:
        - material/environment reflection for glossy paint
        - fake planar reflection using a reflected duplicate subtree
        - render pass based reflection if the project already routes it
  4. Verify routing:
        - reflection nodes should be selected by the reflection Object Source
        - reflection nodes should not appear in normal opaque or transparent passes unless intended
        - floor/ground should receive or composite the reflection
  5. Read properties back and ask for Preview evidence before claiming visual success.

SAFE RESPONSE WHEN EVIDENCE IS MISSING
If there is no screenshot or Preview result, say that the reflection route is configured or planned, not that the car visually has a correct reflection.

COMMON PITFALLS
  - Adding a duplicate reflection car without filtering it out of the normal Draw Opaque pass.
  - Forgetting that a reflection Object Source may select by CarShadow rather than Reflection.
  - Changing paint roughness and calling it a floor reflection.
  - Ignoring transparent windows, which may need separate sorting from the reflected body.
