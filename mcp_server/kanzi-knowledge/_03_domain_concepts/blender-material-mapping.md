---
title: Blender material mapping and texture channels
description: How Blender Principled BSDF properties map to Kanzi PBR material types, including texture channel paths and shader preprocessor defines.
tags: [blender, material, pbr, texture, mapping, basecolor, normal, roughness, metallic, emissive, clearcoat, preprocessor]
---
Blender Material Mapping and Texture Channels

MATERIAL TYPE MAPPING
Blender's Principled BSDF maps to Kanzi material types based on the Clear Coat value:

  Clear Coat = 0  →  PhysicallyBased
  Clear Coat > 0  →  PhysicallyBasedClearCoat

Both types are loaded from the Kanzi Asset Library via Commands.LoadDefaultMaterial.

SCALAR PROPERTY MAPPING
  Blender Principled BSDF        Kanzi Property              Notes
  ─────────────────────────────────────────────────────────────────────
  Base Color (RGB)               BaseColorFactor             HSL conversion: Blender sRGB → Kanzi HSLA
  Alpha                          BaseColorFactor.A           Combined with Base Color alpha
  Roughness                      RoughnessFactor            Direct copy, clamped [0,1]
  Metallic                       MetallicFactor             Direct copy, clamped [0,1]
  Clear Coat                     ClearCoatStrength          Only when > 0; triggers ClearCoat type
  Clear Coat Roughness           ClearCoatRoughness         Only when ClearCoat type is used

COLOR CONVERSION
Blender stores Base Color as sRGB. The pipeline converts to Kanzi's HSLA:
  1. Read Blender sRGB (R, G, B) each in [0, 1]
  2. Convert sRGB → linear RGB (standard gamma decode)
  3. Convert linear RGB → HSL (hue, saturation, luminance)
  4. Pack as (H, S, L, A) where A is the Blender Alpha value
  5. Set on Kanzi material via BaseColorFactor property

TEXTURE CHANNELS
The export pipeline extracts five texture channels from the Principled BSDF node graph:

  Channel        Blender Socket           Kanzi Property              Preprocessor Define
  ─────────────────────────────────────────────────────────────────────────────────────────────
  Base Color     "Base Color"             BaseColorTexture           KANZI_SHADER_USE_BASECOLOR_TEXTURE
  Normal         "Normal" (via Normal     NormalMapTexture           KANZI_SHADER_USE_NORMALMAP_TEXTURE
                 Map node)
  Roughness      "Roughness"              RoughnessTexture           KANZI_SHADER_USE_ROUGHNESS_TEXTURE
  Metallic       "Metallic"               MetallicTexture            KANZI_SHADER_USE_METALLIC_TEXTURE
  Emissive       "Emissive Color"         EmissiveTexture            KANZI_SHADER_USE_EMISSIVE_TEXTURE

TEXTURE EXPORT FLOW
For each channel, the export script walks the node graph:
  1. Find the Principled BSDF input socket (e.g., "Base Color")
  2. Follow links to the source node
  3. For Normal channel: walk through Normal Map nodes (type == "NORMAL_MAP") via their "Color" input
  4. Find the Image Texture node at the end of the chain
  5. Save the image as PNG to the bundle directory
  6. Record the filename in materials.json under the channel key

TEXTURE IMPORT FLOW (KANZI SIDE)
For each texture channel in the MaterialImportPlan:
  1. Import the texture file into the Kanzi project (create Texture resource)
  2. Enable the corresponding KANZI_SHADER_USE_* preprocessor define on the material TYPE (not instance)
  3. Call MaterialTypeSyncWithUniforms() to regenerate uniform bindings
  4. Bind the texture resource to the material INSTANCE property (e.g., BaseColorTexture)

CRITICAL ORDERING: The preprocessor define MUST be enabled BEFORE binding the texture to the instance. If the define is not set, the shader variant does not include the texture sampler, and the bind is a no-op.

NORMAL MAP TRAVERSAL
Normal maps in Blender go through an intermediate Normal Map node:
  Image Texture → [Color output] → Normal Map → [Normal output] → Principled BSDF

The export script's _find_linked_image_node walks through Normal Map nodes by following their "Color" input link to find the source Image Texture node. This handles the common case where the normal map has a color-space override (Non-Color in Blender, which is correct for normal maps).

CLEAR COAT DETECTION
When the Principled BSDF's "Clearcoat" input value is > 0 (or linked to a value > 0), the planner selects PhysicallyBasedClearCoat as the Kanzi material type. The ClearCoatStrength and ClearCoatRoughness values are set on the material instance. The preprocessor define KANZI_SHADER_USE_CLEARCOAT is enabled automatically by the ClearCoat material type.

MATERIAL NAME PRESERVATION
Blender material names are preserved as Kanzi material instance names. Blender's ".001", ".002" suffixes (indicating duplicate materials) are kept as-is to maintain the 1:1 mapping needed for mesh-material rebinding.
