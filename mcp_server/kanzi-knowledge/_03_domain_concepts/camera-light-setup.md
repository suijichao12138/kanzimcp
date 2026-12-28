---
title: Guide — camera and light setup
description: Camera configuration, light types and parameters, shadow settings, and HDR lighting for Kanzi 3D scenes.
tags: [guide, camera, light, shadow, hdr, scene, 3d, rendering]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

Camera and Light Setup

WHEN TO USE
The user wants to set up or adjust the 3D scene lighting, camera positioning, or shadow rendering. Use this when the request mentions "camera", "light", "shadow", "HDR", "scene setup", "viewport", or "rendering quality".

LIGHT TYPES

| Node Type | Description | Key Properties |
|---|---|---|
| Point Light | Omnidirectional light from a point | LightColor, LightIntensity, ConstantAttenuation, LinearAttenuation, QuadraticAttenuation |
| Spot Light | Cone of light in a direction | LightColor, LightIntensity, SpotCutoff (angle), SpotExponent |
| Directional Light | Parallel light (like the sun) | LightColor, LightIntensity, direction via RenderTransformation rotation |

CREATING LIGHTS

```
// Point light
create_node(node_type="Point Light", node_name="MainLight", parent_path="RootPage/Scene")
set_property(target_kind="node", node_path="RootPage/Scene/MainLight", property_name="PointLight.Color", value="Color4(1, 1, 1, 1)")
set_property(target_kind="node", node_path="RootPage/Scene/MainLight", property_name="PointLight.Intensity", value=1.0)

// Directional light for sunlight
create_node(node_type="Directional Light", node_name="SunLight", parent_path="RootPage/Scene")
set_property(target_kind="node", node_path="RootPage/Scene/SunLight", property_name="DirectionalLight.Color", value="Color4(1, 0.95, 0.9, 1)")
set_property(target_kind="node", node_path="RootPage/Scene/SunLight", property_name="DirectionalLight.Intensity", value=1.5)
```

LIGHT POSITIONING
Position lights via RenderTransformation:
```
set_property(target_kind="node", node_path="RootPage/Scene/MainLight",
    property_name="RenderTransformation", value="Srt3D(1, 1, 1, 45, 30, 0, 0, 200, 300)")
```

For directional lights, the rotation controls the light direction. Use Euler angles (X, Y, Z rotation in degrees).

POINT LIGHT ATTENUATION
Control how light intensity falls off with distance:
```
set_property(target_kind="node", node_path="RootPage/Scene/MainLight",
    property_name="PointLight.ConstantAttenuation", value=2)
set_property(target_kind="node", node_path="RootPage/Scene/MainLight",
    property_name="PointLight.LinearAttenuation", value=0.01)
set_property(target_kind="node", node_path="RootPage/Scene/MainLight",
    property_name="PointLight.QuadraticAttenuation", value=0.001)
```

CAMERA SETUP

```
// Create camera
create_node(node_type="Camera", node_name="MainCamera", parent_path="RootPage/Scene")

// Position camera
set_property(target_kind="node", node_path="RootPage/Scene/MainCamera",
    property_name="RenderTransformation", value="Srt3D(1, 1, 1, -30, 0, 0, 0, 0, 500)")

// Configure lens
set_property(target_kind="node", node_path="RootPage/Scene/MainCamera",
    property_name="Camera.FieldOfView", value=60)
set_property(target_kind="node", node_path="RootPage/Scene/MainCamera",
    property_name="Camera.NearClipPlane", value=1)
set_property(target_kind="node", node_path="RootPage/Scene/MainCamera",
    property_name="Camera.FarClipPlane", value=10000)
```

HDR LIGHTING
For PBR materials, use HDR intensity values:
```
// HDR emissive light with high intensity
set_property(target_kind="node", node_path="RootPage/Scene/MainLight",
    property_name="PointLight.Color", value="Color4(1, 0.9, 0.7, 1, 3)")
```

The 5th component in Color4 is HDR intensity (see query_knowledge: "HDR color properties").

SHADOW CONFIGURATION
For shadows to work in Kanzi, THREE things must be configured together:

1. The material type must be told to receive shadows (preprocessor definition)
2. The directional light must have shadow casting enabled (node property)
3. The render pipeline must contain a shadow map pass (render pass)

For the full step-by-step shadow map setup, always call:
  query_knowledge(query="shadow map setup")

Quick reference — correct preprocessor keys for shadow receiving:
```
// Enable receiving directional light shadows on PBR material type
set_preprocessor_definition(material_type_name="SmartPhysicallyBased",
    key="KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW", value=1)

// Set number of directional lights to 1 (must match scene)
set_preprocessor_definition(material_type_name="SmartPhysicallyBased",
    key="KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS", value=1)
// Set point/spot lights to 0 if only directional shadow is needed
set_preprocessor_definition(material_type_name="SmartPhysicallyBased",
    key="KANZI_SHADER_NUM_POINT_LIGHTS", value=0)
set_preprocessor_definition(material_type_name="SmartPhysicallyBased",
    key="KANZI_SHADER_NUM_SPOT_LIGHTS", value=0)
```

IMPORTANT: The keys KANZI_SHADER_RECEIVE_SHADOWS and KANZI_SHADER_SHADOW_CASCADE_COUNT
do NOT exist. Always use KANZI_SHADER_RECEIVE_DIRECTIONAL_SHADOW (value=1 to enable).
See preprocessor-definitions-reference for the full catalogue of valid keys.

COMMON LIGHTING PATTERNS
| Pattern | Lights | Use Case |
|---|---|---|
| 3-point lighting | Key (directional) + Fill (point, low) + Rim (spot, back) | Product showcase |
| Ambient + Directional | Low-intensity point (ambient) + 1 directional | Simple outdoor scene |
| Studio lighting | Multiple point lights at different angles | Demo/car visualization |

COMMON MISTAKES
1. **Light inside geometry**: Position lights outside or above the scene, not at the same position as objects.
2. **Missing attenuation**: Without attenuation, point lights illuminate infinitely. Set ConstantAttenuation=2 as a baseline.
3. **Camera not in Viewport**: The camera must be assigned to the Viewport 2D's camera property to render.
4. **Wrong color format for lights**: Use Color4(r, g, b, a) or Color4(r, g, b, a, intensity) for HDR.
5. **Near clip plane too small**: Setting NearClipPlane to 0 or very small values causes z-fighting. Use 1 or higher.

query_knowledge: property-reference
query_knowledge: render-pass-reference
query_knowledge: preprocessor-definitions-reference
