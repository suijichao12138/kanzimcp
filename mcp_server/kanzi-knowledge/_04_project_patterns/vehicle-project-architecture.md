---
title: Vehicle project architecture pattern
description: Recommended Kanzi project structure for vehicle-focused HMI projects with 3D model, UI controls, state, materials, bindings, and render pipeline.
tags: [project-pattern, vehicle, car, architecture, scene, prefab, state-manager, binding, render-pass, material]
---
Vehicle Project Architecture Pattern

WHEN TO USE
Use this when the user asks to create a car model project, 4WD project, product viewer, or vehicle interaction demo.

ARCHITECTURE GOALS
  - Keep 3D vehicle content reusable as prefabs.
  - Keep user controls separate from the vehicle scene.
  - Keep feature state explicit with custom properties.
  - Keep movable parts independently addressable.
  - Keep render routing understandable and testable.

RECOMMENDED STRUCTURE
  Root 2D / Page
    Viewport 2D
      Scene
        Camera
        Lights
        VehicleRoot
          Body
          Doors
          Windows
          Wheels
          Lights
          Interior
          Reflection or Shadow nodes when needed
    Controls 2D
      Door buttons
      Light buttons
      Camera/weather/material controls

RESOURCE GROUPS
  - Prefabs: imported vehicle prefab, reusable UI panels.
  - Materials: paint, glass, lamp lens, emissive glow, tire, chrome, interior.
  - Property Types: door open bools, light on bools, paint enum, camera enum, weather enum.
  - State Managers: doors, trunk, lights, paint, weather, camera.
  - Render Pass Prefabs: default pass first, specialized transparent/reflection/post effects later.
  - Object Sources and Tags: opaque, transparent, windows, reflection, car shadow, emissive lights.

IMPLEMENTATION ORDER
  1. Import or create the 3D vehicle.
  2. Set up scene, camera, light, and base render pass.
  3. Classify parts and materials.
  4. Add feature properties.
  5. Add controls and triggers.
  6. Add state managers and transitions.
  7. Add bindings.
  8. Add render routing for transparency, reflections, and lights.
  9. Verify each feature separately.

ANTI-PATTERN
Do not start by merging the whole vehicle into one mesh. It makes door opening, wheel motion, material changes, glass routing, lights, and diagnostics much harder or impossible.
