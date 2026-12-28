---
title: Vehicle demo function contracts
description: Functional contract checklist for vehicle demo projects: semantic parts, state managers, triggers, bindings, materials, render routing, and baseline warnings.
tags: [vehicle, car-template, demo, contract, door, light, trigger, binding, state-manager, material, render-pass, object-source, tag]
---
Vehicle Demo Function Contracts

PURPOSE
Functional vehicle demos are not just mesh viewers. Door opening, lights, paint changes, weather, cameras, reflections, and transparent windows depend on a network of nodes, properties, bindings, triggers, state managers, materials, tags, object sources, and render passes.

CONTRACT AREAS
  Vehicle semantic parts
    Body, doors, trunk, hood, windows, sunroof, tires, wheels, calipers, interior, headlights, taillights, and reflection/floor nodes should remain individually addressable when a feature needs them.

  Interaction controls
    Button 2D nodes, Message Triggers, SetProperty actions, and custom bool/enum properties drive feature state.

  State managers
    Door, trunk, weather, paint, camera, and light features often use State Managers. A complete state manager needs states plus transitions.

  Bindings
    Bindings connect UI state, environment state, material properties, transforms, and render pass properties. They must be inspected before deleting or replacing a node.

  Materials
    A visible feature may use multiple material families: paint, glass, lamp lens, emissive glow, interior, tire rubber, and chrome. Changing only one family can make the result look incomplete.

  Render routing
    Transparent windows, reflections, headlights, and shadows may be selected by Tags and Object Sources, then drawn by separate RenderPass branches.

BASELINE WARNINGS
Some demo projects contain known baseline warnings that still allow Preview to run. Treat them as task-specific gates:
  - Headlight or emissive Object Source warnings matter for light tasks.
  - Camera alias warnings matter for camera and viewport tasks.
  - RenderPass/Object Source warnings matter for performance, reflection, transparency, and light tasks.

SAFE MODIFICATION RULE
Before replacing or heavily editing a vehicle demo, inspect the contract. A change is not safe just because the imported mesh appears in the scene. It must preserve or intentionally rebuild the features the user cares about.
