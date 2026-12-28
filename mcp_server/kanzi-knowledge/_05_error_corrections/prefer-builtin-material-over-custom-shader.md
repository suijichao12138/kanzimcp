---
title: Error — reaching for custom shaders when a built-in material fits
description: Don't jump to create_material_type_with_shaders when create_material would do. Default to built-in types.
tags: [error, material, shader, built-in, custom, anti-pattern]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Prefer Built-In Material Types

SYMPTOM
The user says "I need a textured material", "make it look metallic", "I want PBR", or "apply a colour to the car". The assistant calls `create_material_type_with_shaders` with hand-written GLSL instead of `create_material` with a built-in material type.

CORRECTION
Default to `create_material` with a built-in type. Reach for `create_material_type_with_shaders` only when no built-in type can express the effect.

  "Textured surface"       → Textured or SmartPhong (with texture on BaseColorTexture)
  "PBR / realistic"        → SmartPhysicallyBased
  "Phong-lit"              → SmartPhong / SmartVertexPhong
  "Unlit / flat colour"    → Unlit
  "Metallic, rough, glossy" → SmartPhysicallyBased with MetallicFactor / RoughnessFactor

Call `query_knowledge(query="shader reference")` first when unsure — it returns the full catalogue of built-in material types with their purposes, parameters, and preprocessor definition keys.

WHY
  - Built-in materials are tested, maintained across Kanzi versions, and fit the engine's lighting and pipeline assumptions.
  - Custom shaders miss ambient/shadows/env-map integration unless you wire them in yourself.
  - Preprocessor definitions on a built-in type (see tweak-builtin-material-preprocessor) cover most "I need a bit more from this material" cases without leaving the built-in path.
  - Maintenance: a custom shader that works today can fail silently after an engine update if uniform names or conventions change. Built-in types are the compatibility frontier.

WHEN A CUSTOM SHADER IS THE RIGHT ANSWER
  - Animated effect driven by a time uniform (pulsing, flowing, scrolling).
  - Procedural pattern (stripes, checkerboard, noise) with no texture input.
  - View-dependent effect (fresnel, rim-light) not covered by PBR clear-coat.
  - Specialized blending between multiple inputs that no built-in supports.

Even then, consider whether the effect could be driven through a built-in material's existing uniform with a binding, before committing to new shader source.

SECOND-ORDER ERROR
If you find yourself writing GLSL, pause and verify: have you called `query_knowledge(query="shader reference")`? Does the catalogue include a built-in that almost fits, that you could extend with preprocessor definitions (`KANZI_SHADER_USE_EMISSIVE`, `KANZI_SHADER_USE_CLEAR_COAT`, etc.)? Most "custom shader" requests from users are actually requests for "a built-in with one extra feature enabled".
