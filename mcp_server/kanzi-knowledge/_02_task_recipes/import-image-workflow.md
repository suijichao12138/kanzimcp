---
title: Image Import Workflow
description: How to import images, textures, and HDR environment maps into a Kanzi Studio project using the import_image tool.
tags: [import, image, texture, hdr, environment, ibl, cubemap]
source: [api, plugin]
kanzi_version: "4.1"
ignore_refs: [car_body_diffuse]
---

# Image Import Workflow

The `import_image` tool supports three modes for importing images into a Kanzi Studio project.

## Mode: texture

Imports a standard image file (PNG, JPEG, TGA, BMP) and creates a `SingleTexture` resource in the project's Texture Library.

**When to use:** Diffuse maps, normal maps, roughness maps, metallic maps, or any 2D texture that will be bound to a material property.

**Parameters:**
- `file_path` (required): Absolute path to the image file.
- `mode`: `"texture"`

**Result:** Creates a `SingleTexture` resource named after the file (e.g., `car_body_diffuse` from `car_body_diffuse.png`).

**Example:**
```json
import_image(file_path="C:/textures/car_body_diffuse.png", mode="texture")
```

**After import:** Bind the texture to a material property using `set_property(target_kind='resource')`:
```
set_property(target_kind='resource',
  resource_path="Materials/CarBodyMaterial",
  property_name="DiffuseMap",
  value="Textures/car_body_diffuse"
)
```

## Mode: hdr_ibl

Imports an HDR image (.hdr, .exr) and creates two IBL cubemap textures for image-based lighting:
- `<basename>_specular` — Specular IBL cubemap (for reflections)
- `<basename>_irradiance` — Irradiance IBL cubemap (for diffuse ambient lighting)

**When to use:** Setting up IBL lighting for PBR materials without a visible sky background.

**Parameters:**
- `file_path` (required): Absolute path to the HDR file.
- `mode`: `"hdr_ibl"`
- `ibl_resolution` (optional): Cubemap face resolution (power of 2, default 128).
- `ibl_sample_count` (optional): Sample count for IBL generation.

**Result:** Creates two `CubeMapTexture` resources.

**Example:**
```json
import_image(file_path="C:/environments/studio.hdr", mode="hdr_ibl", ibl_resolution=256)
```

## Mode: hdr_full

Imports an HDR image and creates three cubemap textures:
- `<basename>_specular` — Specular IBL cubemap
- `<basename>_irradiance` — Irradiance IBL cubemap
- `<basename>_environment` — Environment cubemap (for background rendering)

**When to use:** Setting up a complete HDR environment with both IBL lighting AND a visible sky/environment background.

**Parameters:**
- `file_path` (required): Absolute path to the HDR file.
- `mode`: `"hdr_full"`
- `ibl_resolution` (optional): IBL cubemap face resolution.
- `environment_cubemap_resolution` (optional): Environment cubemap face resolution.
- `ibl_sample_count` (optional): Sample count for IBL generation.

**Result:** Creates three `CubeMapTexture` resources.

**Example:**
```json
import_image(file_path="C:/environments/outdoor.hdr", mode="hdr_full", ibl_resolution=256, environment_cubemap_resolution=512)
```

## Typical HDR Environment Setup Workflow

1. Import the HDR file with `hdr_full` mode to get all three cubemaps.
2. Assign the environment cubemap to a Composition Target Render Pass for background rendering.
3. Assign the IBL specular/irradiance cubemaps to PBR materials via material properties (`PointLightShadowMap0`, `EnvironmentMap`, etc.).

## Idempotency

All import modes are idempotent. If the expected cubemap textures already exist from a prior import, the tool reuses them instead of re-importing. The result message indicates whether resources were created or reused.

## File Format Support

| Format | Mode | Notes |
|--------|------|-------|
| PNG | texture | Standard 2D texture |
| JPEG | texture | Standard 2D texture |
| TGA | texture | Standard 2D texture |
| BMP | texture | Standard 2D texture |
| HDR | hdr_ibl / hdr_full | Radiance HDR format |
| EXR | hdr_ibl / hdr_full | OpenEXR format |
