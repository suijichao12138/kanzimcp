---
title: Error — passing boolean values to set_preprocessor_definition
description: All KANZI_SHADER_* preprocessor values are integers. Use 0 and 1 for off and on, not false and true.
tags: [error, preprocessor, kanzi-shader, type, integer, boolean, material]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Preprocessor Definition Values Are Integers

SYMPTOM
Calling `configure_material_type` with a boolean-looking value, expecting it to enable a feature:

  set_preprocessor_definition(material_type = "SmartPhysicallyBased",
                              key   = "KANZI_SHADER_USE_SHADOWS",
                              value = true)

The tool may accept the call, but the shader variant does not change, or the key is left unset.

CORRECTION
Every `KANZI_SHADER_*` key takes an integer value. Use:

  0  for off / disabled / none
  1  for on / enabled / default
  2+ for multi-level features (e.g. tone mapping mode selection, number of lights)

Correct form:

  set_preprocessor_definition(material_type = "SmartPhysicallyBased",
                              key   = "KANZI_SHADER_USE_SHADOWS",
                              value = 1)

WHY
Preprocessor definitions are compile-time constants substituted into the shader source before GLSL compilation. They end up in the shader as numeric literals or in `#if` guards that need an integer. `true` and `false` have no meaning in this layer — the definition becomes the string `true`, which then usually fails the `#if` comparison or produces a compilation error downstream.

MULTI-LEVEL KEYS
Some keys are not binary — they select among several variants:

  KANZI_SHADER_TONE_MAPPING        0 = off, other integers select algorithms (linear, Reinhard, ACES, etc.)
  KANZI_SHADER_MAX_LIGHTS          integer count (commonly 1, 2, 4, 8)
  KANZI_SHADER_BLEND_MODE          integer selecting blend equation

Refer to the full catalogue in `query_knowledge(query="shader reference")`'s return value for valid integer ranges per key — guessing a value outside the valid range produces undefined behaviour.

VERIFICATION
After the set, call `configure_material_type` on the material type. The returned value should be the integer you set. If the key is missing from the list, the set didn't land — most commonly the key name is misspelled (they are case-sensitive and follow `KANZI_SHADER_*` exactly).
