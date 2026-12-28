---
title: Recipe — tweak a built-in material via preprocessor definitions
description: Enable extra lights, texture slots, shadows, or other features on a built-in material type without writing custom shaders.
tags: [recipe, material, preprocessor, kanzi-shader, feature, lights, shadows]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Tweak a Built-in Material via Preprocessor Definitions

WHEN TO USE
The user wants a bit more from a built-in material — more lights contributing to shading, an extra texture slot, tone mapping, clear coat, or a similar feature — but not enough to justify a full custom shader. Built-in Kanzi material types expose their feature set through `KANZI_SHADER_*` preprocessor definitions that you can toggle or set to higher values.

CORE IDEA
The shaders that back built-in material types are variant-compiled: each `KANZI_SHADER_*` definition selects how much code the compiler includes. Increasing `KANZI_SHADER_MAX_LIGHTS` from 2 to 4 recompiles the shader to sample four lights. Enabling `KANZI_SHADER_USE_SHADOWS` turns on shadow sampling in the fragment shader.

DISCOVERY
Start by reading what's currently set on the material type:

  list_preprocessor_definitions(material_type = "SmartPhysicallyBased")

This returns every `KANZI_SHADER_*` key that has an explicit value on this material type. Keys not in the list use the engine default.

For the full catalogue of 87 keys, valid values, and descriptions, call `query_knowledge(query="shader reference")` — the preprocessor reference is included in its return value.

COMMON KEYS

  KANZI_SHADER_MAX_LIGHTS                    integer, number of lights considered when shading
  KANZI_SHADER_USE_SHADOWS                   0 or 1, enables shadow sampling
  KANZI_SHADER_TONE_MAPPING                  integer selecting tone mapping mode (0 = none, others select algorithms)
  KANZI_SHADER_USE_CLEAR_COAT                0 or 1, PBR clear-coat layer
  KANZI_SHADER_USE_EMISSIVE                  0 or 1, emissive contribution
  KANZI_SHADER_USE_MORPH_TARGETS             0 or 1, morph-target vertex deformation
  KANZI_SHADER_USE_SKINNING                  0 or 1, GPU skinning

All values are integers, including the boolean-looking ones. Use 1 for on, 0 for off.

STEPS

  1. `configure_material_type` on the material type to see what's already set.
  2. Decide which key(s) to change. Consult the `query_knowledge(query="shader reference")` catalogue if the key's meaning isn't obvious.
  3. Set the key:

       set_preprocessor_definition(material_type = "SmartPhysicallyBased",
                                   key   = "KANZI_SHADER_MAX_LIGHTS",
                                   value = 4)

     The tool updates the definition and triggers a uniform re-sync so the shader is recompiled for the new variant.

  4. Ask the user to refresh the Preview and confirm the visual change.

PITFALLS
  - Values are integers, not booleans. `set_preprocessor_definition(..., value = true)` will not work as you expect.
  - Setting a nonsensical value (e.g. `KANZI_SHADER_MAX_LIGHTS` = 0 when the scene has lights) may compile to a shader that ignores all lighting and produces an unexpected result.
  - Setting unknown keys is silently accepted by the tool but has no effect — verify the key name against `query_knowledge(query="shader reference")`'s catalogue first.
  - Changes on the material **type** affect every material **instance** of that type. If only one of ten materials needs four-light shading, either duplicate the material type first and tweak the copy, or accept the cost of all instances compiling the heavier variant.

VERIFICATION
  - `configure_material_type` after the set should show the new value.
  - Preview reflects the change (more lights visible, shadows appear, etc.).
  - If no visible change happens, confirm the scene actually has enough lights to hit the new limit, or that shadow-casting is configured on the light you expected.

ALTERNATIVES TO CONSIDER
  - If the built-in material type's preprocessor catalogue doesn't cover what you need, you're looking at a custom shader (see create-custom-emissive-material).
  - If you want the change to apply only in a specific state, drive the preprocessor change through a higher-level mechanism rather than toggling definitions at runtime — definitions are a build-time feature.
