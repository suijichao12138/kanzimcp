---
title: Blender pipeline shader preprocessor defines
description: How the Blender import pipeline sets KANZI_SHADER_* preprocessor defines from the exported bundle, including light counts and texture channel enables.
tags: [blender, shader, preprocessor, define, lights, texture, material-type, variant]
---
Blender Pipeline Shader Preprocessor Defines

PURPOSE
The Blender import pipeline automatically configures shader preprocessor defines on Kanzi material types to match the exported scene. This ensures the compiled shader variant includes the correct number of light sources and texture samplers.

LIGHT COUNT DEFINES
After importing lights, the pipeline counts each light type and sets the corresponding defines on every material type used by the imported materials:

  KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS  = count of Directional Light nodes
  KANZI_SHADER_NUM_POINT_LIGHTS        = count of Point Light nodes
  KANZI_SHADER_NUM_SPOT_LIGHTS         = count of Spot Light nodes

These are set per material TYPE (not per instance), because preprocessor defines compile into the shader and affect all instances of that type. If the project already has materials of the same type with different light counts, the pipeline uses the MAXIMUM of the existing and new counts to avoid breaking existing materials.

TONE MAPPING
The pipeline always sets:
  KANZI_SHADER_TONEMAP_REINHARD = 0

This disables Reinhard tone mapping in favor of the project's existing tone mapping mode. If the user wants Reinhard, they can set it manually via set_preprocessor_definition.

TEXTURE CHANNEL ENABLES
When a material has a texture in a given channel, the pipeline enables the corresponding define on the material TYPE before binding the texture to the instance:

  Channel        Preprocessor Define
  ─────────────────────────────────────────────────────
  Base Color     KANZI_SHADER_USE_BASECOLOR_TEXTURE = 1
  Normal         KANZI_SHADER_USE_NORMALMAP_TEXTURE = 1
  Roughness      KANZI_SHADER_USE_ROUGHNESS_TEXTURE = 1
  Metallic       KANZI_SHADER_USE_METALLIC_TEXTURE = 1
  Emissive       KANZI_SHADER_USE_EMISSIVE_TEXTURE = 1

After setting each define, MaterialTypeSyncWithUniforms() is called to regenerate the uniform bindings so the new texture sampler appears in the material's property list.

IMPORTANT: Texture defines are set during apply_blender_materials (Phase 3), not during set_blender_shader_defines (Phase 4). Phase 4 only handles light counts and tone mapping. This separation exists because texture defines are per-material-type (set when each material is created), while light counts are set once across all material types after all lights are known.

DEFINE CONFLICT RESOLUTION
When multiple Blender materials map to the same Kanzi material type (e.g., both use PhysicallyBased), the pipeline merges their defines:
  - Light counts: take the maximum across all materials of that type
  - Texture enables: OR the flags (if any material of this type uses a texture channel, the define is enabled)

This ensures no material loses a feature it needs, at the cost of potentially enabling unused samplers in some instances (minimal performance impact since the texture is not bound).

MANUAL OVERRIDE
Users can override any define after import using set_preprocessor_definition:
  set_preprocessor_definition(material_type_name = "PhysicallyBased",
                              key = "KANZI_SHADER_NUM_POINT_LIGHTS",
                              value = 4)

See preprocessor-definitions-reference for the full catalog of available defines.
