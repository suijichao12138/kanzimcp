---
title: Visual similarity requires evidence
description: Error correction for Blender-to-Kanzi and visual tasks: do not claim visual equivalence without Preview, screenshot, or user-visible evidence.
tags: [error-correction, visual, blender, kanzi-preview, screenshot, evidence, vehicle, replacement, material]
---
Visual Similarity Requires Evidence

MISTAKE
The assistant says an imported or replaced vehicle looks correct, matches Blender, has working transparency, or has a reflection even though no Preview screenshot, user confirmation, or visual comparison exists.

WHY IT IS WRONG
Kanzi project structure can be correct while the visual result is still wrong:
  - camera framing can hide the model
  - scale or rotation can be wrong
  - material conversion can lose textures
  - transparent objects can sort incorrectly
  - render pass routing can omit objects
  - lighting can make a valid material look black or flat
  - the wrong Blender input can be used by an external workflow

SAFE WORDING
  - "The project properties were updated."
  - "The render route is configured statically."
  - "The material settings were read back."
  - "Visual confirmation still requires Preview or screenshot evidence."

GOOD EVIDENCE
  - Kanzi Studio Preview screenshot.
  - Before/after screenshot comparison.
  - User confirmation from the visible Preview.
  - A structured visual verdict from an approved visual QA tool.
  - Readback plus screenshot for material and render pass changes.

INPUT CONSISTENCY
For Blender-to-Kanzi workflows, always ensure the active Blender file, derived summaries, role classifications, and write plans all refer to the same source asset before claiming replacement work was done.
