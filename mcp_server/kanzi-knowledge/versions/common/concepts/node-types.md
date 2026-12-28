---
title: Node types reference
description: Common Kanzi node types, what they render, and when to use each.
tags: [node, type, 2d, 3d, scene, viewport, camera, light, layout, button]
source: [docs, api]
kanzi_version: 4.1.0-alpha2
---
Kanzi Node Types

PURPOSE
Quick reference to the node types you create most often with `create_node`. The `node_type` argument is a string — it must match exactly one of the names below. Names are stable between Kanzi 3.9 and 4.x; new types are additive.

COMMON TYPES BY FAMILY

Containers (no rendering, used to group and transform children):
  Empty Node 2D         — 2D organizing container, also used as a transform anchor
  Empty Node 3D         — 3D organizing container under a Scene
  Scene                 — 3D scene root, holds camera, lights, 3D models
  Viewport 2D           — 2D viewport that renders a Scene with a RenderPass prefab
  Page                  — UI page, usually a full-screen view
  Page Host             — manages active Page (handles navigation)
  Activity Host 2D/3D   — activation-based alternative to Page Host

2D content:
  Image 2D              — 2D image / texture display
  Text Block 2D         — styled text
  Button 2D             — clickable button with built-in Pressed/Clicked messages
  Toggle Button 2D      — two-state button
  Slider 2D             — draggable slider
  Nine-Patch Image      — resizable 9-patch image
  Stack Layout 2D       — row/column stack
  Grid Layout 2D        — grid layout with cells

3D content:
  Model3D               — 3D mesh with material (import result is usually this)
  Mesh                  — raw 3D mesh (lower level than Model3D)
  Camera                — defines view; has Camera.Fov, Camera.ZNear, Camera.ZFar
  Directional Light     — infinite-distance light with a direction
  Point Light           — omni-directional local light
  Spot Light            — cone light with direction and angle
  Text Block 3D         — 3D text

Prefab instancing:
  Prefab View 2D        — instantiates a 2D prefab
  Prefab View 3D        — instantiates a 3D prefab

LIGHT CREATION
Pass the specific kind to `create_node`'s `node_type` ("Point Light", "Spot Light", or "Directional Light"). The resulting node is constructed with the matching `LightType` and exposes the type-specific properties listed below. Do not pass just "Light" — that creates a default (Directional) light.

LIGHT PROPERTY NAMING
Light properties are PER-KIND, not shared. The right color/position/attenuation property depends on the LightType:

  Directional Light:
    DirectionalLightColor       — HSLA color (with HDR Intensity channel)
    DirectionalLightDirection   — direction vector (typically set via the node's transformation rotation)

  Point Light:
    PointLightColor             — HSLA color (with HDR Intensity channel)
    PointLightPosition          — position offset (typically set via the node's transformation translation)
    PointLightRadius            — falloff radius
    PointLightAttenuation       — Vector3D (Constant, Linear, Quadratic). Common value: "2,0,0"

  Spot Light:
    SpotLightColor              — HSLA color (with HDR Intensity channel)
    SpotLightDirection          — direction vector
    SpotLightConeAngle          — cone angle in degrees
    SpotLightAttenuation        — Vector3D (Constant, Linear, Quadratic)

Setting the wrong per-kind property (e.g. `PointLightColor` on a Directional Light) does nothing — match the property prefix to the LightType.

EMPTY NODE vs BUTTON
Empty Node has no built-in input handling. If you want click responses you must use Button 2D / Button 3D — they emit `Button.Pressed` and `Button.Clicked` messages that a Message Trigger can listen to. Adding a Message Trigger to an Empty Node will not fire on input.

CREATION PATTERN
A typical creation call:

  create_node(node_type="Button 2D", node_name="Open Door", parent_path="Screens/DefaultScreen/Content")

Parent path is the absolute project path of the parent node. `node_name` becomes the child key under that parent.
