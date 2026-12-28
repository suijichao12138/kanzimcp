---
title: Recipe — create a textured PBR material
description: Load a built-in PBR material type and bind a texture (base color, normal map, roughness, metallic) to a 3D object — the image-mapped path for surfaces that need photoreal detail.
tags: [recipe, material, pbr, texture, image-mapped, normal-map, base-color, roughness, metallic, built-in, smart-physically-based]
source: [docs, plugin]
kanzi_version: 4.1.0-alpha2
---
Create a Textured PBR Material

WHEN TO USE
The user wants a PBR (physically based) material on a 3D object — a car body, a product rendering, anything meant to look photorealistic under image-based lighting. Before reaching for a custom shader, use the built-in PBR material type.

PREFERRED PATH — BUILT-IN PBR TYPE
The plugin ships `create_material` that loads a built-in material type from the Kanzi Asset Library. PBR lives there.

  1. Call `create_material` with one of the PBR type names:
       material_type = "SmartPhysicallyBased"              (standard PBR)
       material_type = "SmartVertexPhysicallyBased"        (vertex-lit variant)
     And give it a name:
       material_name = "CarBodyMaterial"

  2. The call returns the created material instance. Note the instance name — subsequent property sets use that name, not the type name.

  3. Set the PBR factors on the material instance with `set_property(target_kind='resource', ...)`:
       BaseColorFactor   — base colour (RGBA). Accepts "r, g, b, a" or a Color string.
       MetallicFactor    — 0.0 = dielectric, 1.0 = metallic.
       RoughnessFactor   — 0.0 = mirror, 1.0 = fully diffuse.
     Example values for a red painted car body: BaseColorFactor "0.8, 0.1, 0.1, 1.0", MetallicFactor 0.9, RoughnessFactor 0.15.

  4. Attach a texture. Create a texture resource from an image file (`create_resource` with the texture type and path), then set it on the material's texture slot (`BaseColorTexture` or equivalent — confirm the exact slot name with `list_properties(target_kind='resource', frequently_added_only=true)` on the material).

  5. Assign the material to the mesh with `set_property(target_kind='node', ...)`:
       node path = <Model3D node>
       property  = "Node3D.Material"
       value     = <material instance name from step 1>

ENVIRONMENT LIGHTING
PBR looks correct only with meaningful lighting. If the scene has only a single Directional Light, the surface will look flat. For product-style rendering, add an IBL (image-based lighting) environment texture:

  Scene.SceneEnvironmentTexture  — set to an HDRI cubemap resource.

If no cubemap exists yet, ask the user whether they have an HDRI file, or suggest creating a simple three-light rig (key + fill + rim) as an alternative.

LISTING BUILT-IN TYPES
If the user asks for a "textured material" generically and you're unsure which type fits, call `query_knowledge(query="shader reference")` — it returns the full catalogue of built-in material types with descriptions. Do not guess names. Other common types:

  SmartPhong                 — classic Phong shading, no PBR
  SmartVertexPhong           — vertex-lit Phong
  Textured                   — unlit textured surface
  Unlit                      — flat colour, no lighting

PITFALLS
  - Calling `set_property(target_kind='resource', ...)` with the material type name instead of the instance name — no-op or error. See property-discovery.
  - Setting BaseColorFactor alone without a BaseColorTexture and expecting the texture to show up — the factor tints; the texture provides the image.
  - Forgetting to assign the material to the mesh's Node3D.Material after creating it — the material exists but nothing uses it.
  - Setting RoughnessFactor to 0.0 and expecting the scene to react — mirror-like PBR without an environment texture looks black.

VERIFY
  - get_property(target_kind='node', <mesh>, "Node3D.Material")(<mesh>, "Node3D.Material") returns the material instance name.
  - Preview shows the material rendering (ask the user to confirm visually).
  - If the surface looks black, check step-by-step: lights exist, environment texture set, roughness is not zero.
