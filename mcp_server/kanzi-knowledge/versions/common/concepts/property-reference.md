---
title: Common property reference
description: Canonical property names per node type — Node2D, Node3D, Image2D, TextBlock2D, Button, Camera, lights, Scene, Viewport2D.
tags: [property, node, node2d, node3d, image, textblock, button, camera, light, scene, viewport]
source: [api, docs]
kanzi_version: 4.1.0-alpha2
---
Common Kanzi Properties

PURPOSE
Canonical property names for the node types you most often get or set through `get_property(target_kind='node')` / `set_property(target_kind='node')` / `add_property(target_kind='node')`. Property names are case-sensitive and include the type prefix where shown.

HIGH-PRIORITY CONSTRAINT — `MeshMaterial` (Mesh Material) is 3D-model-exclusive
`MeshMaterial` is the built-in material slot owned by primitive mesh nodes (Box, Sphere,
Plane, Model). It is NOT an attachable Property Type and CANNOT be added to anything else —
in particular it cannot be recorded onto a State / State Object, attached to a node via
`add_property`, or used as a binding source by name. `add_property(..., "MeshMaterial")`
is rejected.

When you need a material reference that IS attachable and reusable (e.g. to switch material
per state, or to expose a material on a node for binding), use `Model3D.Material` instead —
it is a freely-attachable Material-reference Property Type that works with `add_property` /
`set_property` on nodes, states, and state objects. So:
- ❌ `add_property(state, "MeshMaterial")` → rejected
- ✅ `add_property(state, "Model3D.Material")` → works, then `set_property` it to a Material name

Never loop on `MeshMaterial`; switch to `Model3D.Material`.

UNIVERSAL (every node)
  Node.Name                    — node name
  Node.Visible                 — bool visibility
  Node.Enabled                 — bool enabled state
  Node.Opacity                 — float 0..1
  Node.HitTestable             — bool, whether node receives input

NODE2D
  Node2D.Width, Node2D.Height                           — float, layout size
  Node2D.ActualWidth, Node2D.ActualHeight               — float, computed after layout
  Node2D.LayoutTransformation                           — 2D layout transform
  Node2D.RenderTransformation                           — 2D render-time transform
  Node2D.BackgroundBrush, Node2D.ForegroundBrush        — Brush resource

NODE3D
  Node3D.LayoutTransformation   — 3D layout transform: scale, rotation (Euler, degrees, XYZ order), translation
  Node3D.RenderTransformation   — render-time 3D transform
  Node3D.MeshResource           — mesh resource reference (for Model3D / Mesh nodes)

IMAGE2D
  Image2D.Image                 — Texture resource reference
  Image2D.StretchType           — enum: None, Fill, Uniform, UniformFill

TEXTBLOCK2D
  TextBlock2D.Text              — string content
  TextBlock2D.FontFamily        — string
  TextBlock2D.FontSize          — float
  TextBlock2D.TextColor         — Color

BUTTON (2D and 3D share these)
  Button.FocusState             — focus state
  Button.IsDown                 — bool, is the button currently pressed
  Button.IsPressed              — bool, press toggle state

CAMERA
  Camera.Fov                    — field of view in degrees
  Camera.ZNear                  — near clip plane
  Camera.ZFar                   — far clip plane
  Camera.ProjectionType         — enum: Perspective, Orthographic
  Camera.AspectRatio            — aspect ratio override
  Camera.DisableAspectRatio     — bool, use viewport aspect instead
  Camera.OrthographicSize       — orthographic size (when projection is orthographic)

LIGHTS
Each light type has its own color property. Match the property prefix to the LightType:
  Directional Light:
    DirectionalLightColor       — HSLA color (with HDR Intensity channel)
    DirectionalLightDirection   — direction vector (typically set via Node3D.RenderTransformation rotation)

  Point Light:
    PointLightColor             — HSLA color (with HDR Intensity channel)
    PointLightPosition          — position offset (typically set via Node3D.LayoutTransformation translation)
    PointLightRadius            — falloff radius
    PointLightAttenuation       — Vector3D (Constant, Linear, Quadratic). Common value: "2,0,0"

  Spot Light:
    SpotLightColor              — HSLA color (with HDR Intensity channel)
    SpotLightDirection          — direction vector
    SpotLightConeAngle          — cone angle in degrees
    SpotLightAttenuation        — Vector3D (Constant, Linear, Quadratic)

Setting the wrong per-kind property (e.g. PointLightColor on a Directional Light) does nothing — match the property prefix to the LightType.

SCENE
  Scene.Camera                  — Camera node reference (the active camera for the scene)
  GlobalAmbient                  — global ambient color. NOTE: use without the Scene. prefix — the property name is just "GlobalAmbient".
  SceneEnvironmentTexture        — IBL environment cubemap texture reference (specular cubemap for PBR reflections). NOTE: use without the Scene. prefix — the property name is just "SceneEnvironmentTexture".

VIEWPORT2D
  Viewport2D.Camera             — Camera node reference
  Viewport2D.RenderPassPrefab   — RenderPass prefab reference (the viewport renders through this pipeline)

MATERIAL RESOURCE PROPERTIES (`set_property(target_kind='resource')`)
Material instance properties depend on the material type. Commonly available:
  Diffuse, Ambient, Emissive, SpecularColor      — colors on Phong-family material types
  BlendIntensity                                  — float, blend control
  MaterialType                                    — reference to a material type resource
  BaseColorFactor                                 — PBR base color on SmartPhysicallyBased and similar
  MetallicFactor                                  — PBR metallic
  RoughnessFactor                                 — PBR roughness

READBACK CAVEAT
`Node3D.LayoutTransformation` may return `null` from `get_property(target_kind='node')` even when a transform is in effect. Treat the Preview as the source of truth for visible state.

PROPERTY DISCOVERY
When you don't know which properties are available on a node:
  list_properties(target_kind='node')                       — properties currently set
  list_properties(target_kind='node', frequently_added_only=true)      — properties available to add on this node type
  add_property(target_kind='node')                          — add a property so it becomes readable
  remove_property(target_kind='node')                       — remove the override, revert to default
