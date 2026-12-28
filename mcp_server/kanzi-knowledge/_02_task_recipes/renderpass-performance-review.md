---
title: Recipe — review RenderPass performance candidates
description: Conservative RenderPass performance workflow for inspecting pass hierarchy, Object Sources, Tags, and static optimization candidates.
tags: [recipe, render-pass, renderpass, performance, object-source, tag, routing, optimization, transparent, reflection]
---
RenderPass Performance Review

WHEN TO USE
Use this when the user asks to optimize rendering, create a performance RenderPass, analyze an existing pipeline, add transparent shell rendering, or add reflections.

CORE RULE
RenderPass structure is not a performance measurement. A static report can identify candidates, but GPU timing or Preview profiling is required before claiming that performance improved.

WORKFLOW
  1. Query the render pass reference before changing anything.
  2. Inspect Render Pass Prefabs, child render passes, Viewport assignments, Object Sources, and Tags.
  3. Build the static route graph:
        Viewport -> Render Pass Prefab -> Draw pass -> Object Source -> Tag filters -> nodes
  4. Identify candidates:
        - transparent overdraw review
        - reflection pass cost review
        - shadow caster filter review
        - unassigned Object Sources
        - unassigned Tags
        - repeated Composition Target passes
        - high resolution offscreen targets
        - disabled or legacy passes
  5. Propose one small change at a time.
  6. Verify by reading properties back and asking for Preview or profiling evidence for visual and timing claims.

SAFE FIRST CHANGES
  - Split opaque and transparent objects with Tag Filter Object Sources.
  - Ensure reflection passes render only the required subset.
  - Lower offscreen target resolution only when visual quality remains acceptable.
  - Disable a pass only after checking it is not referenced by the active viewport or runtime bindings.

WHAT NOT TO DO
Do not delete an Object Source or Tag just because a static graph did not reach it. Runtime bindings, scripts, or future states may still reference it.

REPORTING LANGUAGE
Say "static optimization candidates" until there is runtime evidence. Say "performance improvement" only after timing evidence.
