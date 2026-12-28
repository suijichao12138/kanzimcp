---
title: Recipe — vehicle door and light workflows
description: Vehicle-specific workflow for door open/close and headlight/taillight on/off features using properties, triggers, bindings, materials, and state managers.
tags: [recipe, vehicle, car, door, light, headlight, taillight, trigger, state-manager, binding, material, emissive]
---
Vehicle Door and Light Workflows

WHEN TO USE
Use this when the user asks for car door open/close, trunk open, hood open, headlights on, or taillights on.

START WITH CONTRACT INSPECTION
Before creating anything, inspect the vehicle structure:
  - door nodes: FL_Door, FR_Door, DoorFL, DoorFR, trunk, hood
  - lamp nodes or materials: Headlight, Taillight, Lamp, Light, Emissive
  - existing bool or enum properties
  - triggers and SetProperty actions
  - state managers and transitions

DOOR WORKFLOW
  1. Create or reuse one bool property per movable panel, for example FL_Door_Open.
  2. Create or reuse a Button 2D.
  3. Add a Message Trigger for Button.Click.
  4. Add a SetProperty action that changes the bool property.
  5. Add a State Manager to the door node or hinge parent.
  6. Create Closed and Open states.
  7. Add transitions both ways.
  8. Bind the current state or state-driving property to the bool.
  9. Verify the bool changes, then verify state transition wiring.

LIGHT WORKFLOW
  1. Create or reuse a bool property such as Headlights_On or IsLightOn.
  2. Use a Button 2D + Message Trigger + SetProperty action to drive it.
  3. Identify both lamp lens and emissive material families when present.
  4. Drive material properties such as EmissiveFactor, BlendIntensity, BaseColorFactor, or a material state manager.
  5. If an Object Source named Emissive_Light exists, verify the lamp geometry is selected by that source or tag route.
  6. Verify property readback. Visual brightness still requires Preview evidence.

IMPORTANT PITFALLS
  - Do not animate a door mesh whose pivot is in the center unless a hinge parent node is available.
  - Do not drive only the lamp lens if the visible glow is on a separate emissive material.
  - Do not treat baseline headlight Object Source warnings as blockers for unrelated tasks, but do revisit them for light tasks.
  - Do not skip state transitions; states without transitions usually do not animate.

RELATED ENTRIES
  door-animation
  binding-cookbook
  car-template-function-contracts
