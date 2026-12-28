---
title: RenderPass, Object Source, and Tag routing
description: How Kanzi vehicle demos route opaque, transparent, reflection, light, and shadow objects through RenderPass, Object Source, and Tag filters.
tags: [render-pass, renderpass, object-source, tag, routing, transparent, reflection, glass, opaque, vehicle]
---
RenderPass, Object Source, and Tag Routing

PURPOSE
Render routing decides which nodes are drawn by which passes. Vehicle demos often rely on Tags and Object Sources to separate opaque body, glass, reflections, emissive lights, and shadows.

CORE CONCEPTS
  Tag
    Semantic marker on nodes, such as Transparent, Windows, Reflection, Ground, CarShadow, or Emissive_Light.

  Object Source
    A pipeline item that selects nodes, often by including or excluding Tags.

  RenderPass
    A rendering operation. Draw Objects style passes can reference an Object Source.

  Render Pass Prefab
    A hierarchy of render passes assigned to a Viewport 2D.

COMMON VEHICLE ROUTES
  Opaque
    Draw Opaque -> Object Source Opaque -> excludes Transparent, Windows, Reflection.

  Transparent glass
    Draw Transparent -> Object Source Glass or Transparent -> includes Transparent and Windows. Some projects use a fixed sort filter for glass.

  Reflection
    Draw Reflection -> Object Source Car Shadow or Reflection -> includes CarShadow or Reflection tags. The reflected subtree may be separate from the main car.

  Emissive lights
    Draw Head Lights or similar pass -> Object Source Emissive_Light -> selects light geometry or materials.

WHY THIS MATTERS
Changing a material is not enough if the node is drawn by the wrong pass. A transparent shell in the opaque pass can sort incorrectly. A reflection duplicate in the opaque pass can show as a second car. A light material outside the emissive route may not glow as expected.

VALIDATION CHECKLIST
  - The node has the intended tags.
  - The Object Source includes or excludes those tags as intended.
  - The Draw Objects pass points to the intended Object Source.
  - The active Viewport uses the Render Pass Prefab containing that pass.
  - No unrelated functional nodes were swept into the same route.
