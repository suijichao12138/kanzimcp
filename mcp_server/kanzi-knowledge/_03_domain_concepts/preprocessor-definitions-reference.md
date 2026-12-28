---
title: Preprocessor definitions reference
description: Catalog of KANZI_SHADER_* preprocessor definition keys controlling material type shader variants.
tags: [preprocessor, shader, material-type, variant, compile-time, define]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
KANZI SHADER PREPROCESSOR DEFINITIONS REFERENCE
================================================

Preprocessor definitions control which shader features/variants are compiled into a material type.
They are set per-material-type and apply to all materials based on that type.
Use the set_preprocessor_definition tool to change any value.
Use the list_preprocessor_definitions tool to see current values on a material type.

IMPORTANT RULES:
- Values are integers (0/1 for booleans, counts for lights/bones/morph targets)
- Only set ONE tone mapping mode to 1 at a time; set the others to 0
- KANZI_SHADER_USE_PBR_METALLIC_ROUGHNESS and KANZI_SHADER_USE_PBR_SPECULAR_GLOSSINESS are mutually exclusive
- Changes take effect immediately and sync uniforms automatically

==============================
LIGHTING
==============================
KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS
  Controls: Number of directional light nodes used by the material
  Values: integer >= 0 (default: 1)
  Applies to: VertexPhong, SmartVertexPhong, FragmentPhong, SmartFragmentPhong, PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_NUM_POINT_LIGHTS
  Controls: Number of point light nodes used by the material
  Values: integer >= 0 (default: 2)
  Applies to: VertexPhong, SmartVertexPhong, FragmentPhong, SmartFragmentPhong, PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_NUM_SPOT_LIGHTS
  Controls: Number of spot light nodes used by the material
  Values: integer >= 0 (default: 1)
  Applies to: VertexPhong, SmartVertexPhong, FragmentPhong, SmartFragmentPhong, PhysicallyBased, SmartPhysicallyBased

==============================
SHADOWS
==============================
KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW
  Controls: Whether the material receives shadows from directional lights
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_RECEIVE_POINT_SHADOW
  Controls: Whether the material receives shadows from point lights
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_RECEIVE_SPOT_SHADOW
  Controls: Whether the material receives shadows from spot lights
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_RECEIVE_PLANAR_REFLECTION
  Controls: Whether the material receives planar reflections
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

==============================
TONE MAPPING (mutually exclusive — set only one to 1)
==============================
KANZI_SHADER_TONEMAP_REINHARD
  Controls: Enables Reinhard tone mapping (default for PhysicallyBased)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_TONEMAP_ACES
  Controls: Enables ACES filmic tone mapping (Krzysztof Narkowicz approximation)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_TONEMAP_FILMIC
  Controls: Enables filmic tone mapping (Jim Hejl / Richard Burgess-Dawson)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_TONEMAP_LINEAR
  Controls: Enables linear tone mapping (no tone mapping curve)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_TONEMAP_UNCHARTED
  Controls: Enables Uncharted 2 filmic tone mapping (John Hable)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

==============================
ALPHA / TRANSPARENCY
==============================
KANZI_SHADER_USE_ALPHA
  Controls: Uses the alpha channel of base color for blend mode transparency
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong, PhysicallyBased

KANZI_SHADER_USE_ALPHA_CUTOFF
  Controls: Enables alpha masking (mask mode — pixels below threshold are discarded)
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong, PhysicallyBased

==============================
VERTEX DATA
==============================
KANZI_SHADER_VERTEX_COLOR
  Controls: Uses vertex color data from mesh vertices
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong, PhysicallyBased

==============================
SKINNING
==============================
KANZI_SHADER_SKINNING_BONE_COUNT
  Controls: Number of bones used for skeletal mesh skinning
  Values: integer >= 0 (default: 0 = no skinning)
  Applies to: VertexPhong, SmartVertexPhong, FragmentPhong, SmartFragmentPhong

==============================
MORPH TARGETS
==============================
KANZI_SHADER_MORPH_TARGET_COUNT
  Controls: Number of morph targets that can be active simultaneously
  Values: integer >= 0 (default: 0 = no morph targets)
  Applies to: VertexPhong, SmartVertexPhong, FragmentPhong, SmartFragmentPhong

KANZI_SHADER_USE_MORPH_DATA_TEXTURE
  Controls: Uses a texture to store morph data instead of vertex attributes
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong

KANZI_SHADER_USE_MORPH_TARGET_NORMALS
  Controls: Each morph target uses its own normals instead of the base mesh normals
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong

KANZI_SHADER_USE_MORPH_TARGET_TANGENTS
  Controls: Each morph target uses its own tangents instead of the base mesh tangents
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong

KANZI_SHADER_USE_MORPH_NORMAL_LIMIT
  Controls: Limits the difference between generated morph normals and the base mesh normals
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong

==============================
COLOR CORRECTION
==============================
KANZI_SHADER_USE_EXPOSURE
  Controls: Enables exposure compensation (simulates camera exposure)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_USE_GAMMA_CORRECTION
  Controls: Enables gamma correction (linearizes output color)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

==============================
PBR WORKFLOW (mutually exclusive)
==============================
KANZI_SHADER_USE_PBR_METALLIC_ROUGHNESS
  Controls: Uses metallic-roughness PBR workflow (default)
  Values: 0 (off), 1 (on — default)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_USE_PBR_SPECULAR_GLOSSINESS
  Controls: Uses specular-glossiness PBR workflow (KHR_materials_pbrSpecularGlossiness)
  Values: 0 (off), 1 (on — requires METALLIC_ROUGHNESS=0)
  Applies to: PhysicallyBased, SmartPhysicallyBased

==============================
REFLECTIONS / IBL
==============================
KANZI_SHADER_USE_REFLECTION_CUBE
  Controls: Enables cubemap environment reflections
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong, PhysicallyBased

KANZI_SHADER_USE_LIGHT_IMAGE_BASED
  Controls: Enables image-based lighting (IBL) using cubemap for environment diffuse/specular
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_USE_BRDF_LOOKUP_TABLE
  Controls: Uses a BRDF lookup table (LUT) for precomputed reflectance
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

==============================
NORMAL MAPPING
==============================
KANZI_SHADER_USE_NORMALMAP_TEXTURE
  Controls: Enables normal map texture for surface detail
  Values: 0 (off), 1 (on)
  Applies to: VertexPhong, FragmentPhong, PhysicallyBased

KANZI_SHADER_USE_NORMALMAP_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the normal map (0 = first UV, 1 = second UV)
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_NORMALMAP_TEXTURE_DETAIL
  Controls: Enables a second (detail) normal map texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_EXPLICIT_BINORMALS
  Controls: Uses explicit binormals from mesh; shader will not reconstruct them
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

==============================
BASE COLOR TEXTURE
==============================
KANZI_SHADER_USE_BASECOLOR_TEXTURE
  Controls: Enables base color (albedo) texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_USE_BASECOLOR_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the base color texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_BASECOLOR_TEXTURE_DETAIL
  Controls: Enables a second (detail) base color texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_BASECOLOR_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail base color texture
  Values: 0 or 1
  Applies to: PhysicallyBased

==============================
EMISSIVE TEXTURE
==============================
KANZI_SHADER_USE_EMISSIVE_TEXTURE
  Controls: Enables emissive (self-illumination) texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased

KANZI_SHADER_USE_EMISSIVE_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the emissive texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_EMISSIVE_TEXTURE_DETAIL
  Controls: Enables a second (detail) emissive texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_EMISSIVE_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail emissive texture
  Values: 0 or 1
  Applies to: PhysicallyBased

==============================
METALLIC TEXTURE (metallic-roughness workflow)
==============================
KANZI_SHADER_USE_METALLIC_TEXTURE
  Controls: Enables metallic map texture (read from blue channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_METALLIC_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the metallic texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_METALLIC_TEXTURE_DETAIL
  Controls: Enables a second (detail) metallic texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_METALLIC_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail metallic texture
  Values: 0 or 1
  Applies to: PhysicallyBased

==============================
ROUGHNESS TEXTURE (metallic-roughness workflow)
==============================
KANZI_SHADER_USE_ROUGHNESS_TEXTURE
  Controls: Enables roughness map texture (read from green channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_ROUGHNESS_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the roughness texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_ROUGHNESS_TEXTURE_DETAIL
  Controls: Enables a second (detail) roughness texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_ROUGHNESS_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail roughness texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_ROUGHNESS_ONE_LOD_OFFSET
  Controls: LOD offset applied when roughness is 1 (maximum roughness)
  Values: integer offset value (default: 0)
  Applies to: PhysicallyBased

==============================
OCCLUSION TEXTURE
==============================
KANZI_SHADER_USE_OCCLUSION_TEXTURE
  Controls: Enables ambient occlusion texture (read from red channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_OCCLUSION_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the occlusion texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_OCCLUSION_TEXTURE_DETAIL
  Controls: Enables a second (detail) occlusion texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_OCCLUSION_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail occlusion texture
  Values: 0 or 1
  Applies to: PhysicallyBased

==============================
SPECULAR-GLOSSINESS WORKFLOW TEXTURES
==============================
KANZI_SHADER_USE_DIFFUSE_TEXTURE
  Controls: Enables diffuse color texture (specular-glossiness workflow)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased (requires USE_PBR_SPECULAR_GLOSSINESS=1)

KANZI_SHADER_USE_DIFFUSE_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the diffuse texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_DIFFUSE_TEXTURE_DETAIL
  Controls: Enables a second (detail) diffuse texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_DIFFUSE_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail diffuse texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_GLOSSINESS_TEXTURE
  Controls: Enables glossiness map texture (read from alpha channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased (requires USE_PBR_SPECULAR_GLOSSINESS=1)

KANZI_SHADER_USE_GLOSSINESS_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the glossiness texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_GLOSSINESS_TEXTURE_DETAIL
  Controls: Enables a second (detail) glossiness texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_GLOSSINESS_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail glossiness texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_SPECULAR_TEXTURE
  Controls: Enables specular color texture (specular-glossiness workflow)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased (requires USE_PBR_SPECULAR_GLOSSINESS=1)

KANZI_SHADER_USE_SPECULAR_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the specular texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_SPECULAR_TEXTURE_DETAIL
  Controls: Enables a second (detail) specular texture
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_SPECULAR_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail specular texture
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_SPECULAR_ANTI_ALIASING
  Controls: Enables specular anti-aliasing for high-frequency surface detail
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

==============================
CLEAR COAT
==============================
KANZI_SHADER_USE_CLEARCOAT
  Controls: Enables clear coat layer (transparent lacquer-like coating, KHR_materials_clearcoat)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased, PhysicallyBasedClearCoat

KANZI_SHADER_USE_CLEARCOAT_NORMALMAP_TEXTURE
  Controls: Enables normal map for the clear coat layer
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_NORMALMAP_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the clear coat normal map
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_NORMALMAP_TEXTURE_DETAIL
  Controls: Enables a second (detail) clear coat normal map
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_NORMALMAP_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail clear coat normal map
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_ROUGHNESS_TEXTURE
  Controls: Enables roughness map for the clear coat layer (read from green channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_ROUGHNESS_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the clear coat roughness map
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_ROUGHNESS_TEXTURE_DETAIL
  Controls: Enables a second (detail) clear coat roughness map
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_ROUGHNESS_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail clear coat roughness map
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_STRENGTH_TEXTURE
  Controls: Enables strength (intensity) map for the clear coat layer (read from red channel)
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_STRENGTH_TEXTURE_COORDINATE_INDEX
  Controls: Which UV set to use for the clear coat strength map
  Values: 0 or 1
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_STRENGTH_TEXTURE_DETAIL
  Controls: Enables a second (detail) clear coat strength map
  Values: 0 (off), 1 (on)
  Applies to: PhysicallyBased

KANZI_SHADER_USE_CLEARCOAT_STRENGTH_TEXTURE_COORDINATE_INDEX_DETAIL
  Controls: Which UV set to use for the detail clear coat strength map
  Values: 0 or 1
  Applies to: PhysicallyBased

==============================
SCREEN-SPACE EFFECTS
==============================
KANZI_SHADER_RECEIVE_SSR
  Controls: Whether the material receives screen-space reflections (SSR)
  Values: 0 (off, default), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased, PhysicallyBasedClearCoat

KANZI_SHADER_RECEIVE_SSAO
  Controls: Whether the material receives screen-space ambient occlusion (SSAO)
  Values: 0 (off, default), 1 (on)
  Applies to: PhysicallyBased, SmartPhysicallyBased, PhysicallyBasedClearCoat

IMPORTANT: When either SSR or SSAO is enabled, the shader uses screen-space coordinates.
If these defines are missing from a material type that references them in its shaders,
shader compilation will fail with "undefined macro" errors. Use set_preprocessor_definition
to set them to 0 (disabled) or 1 (enabled) before the material type is used.

==============================
DEBUG
==============================
KANZI_SHADER_DEBUG_OUTPUT
  Controls: Enables debug visualization output in shaders
  Values: 0 (off), 1 (on)
  Applies to: All material types (where supported)
