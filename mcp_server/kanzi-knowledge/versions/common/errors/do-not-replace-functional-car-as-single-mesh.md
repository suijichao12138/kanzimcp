---
title: Do not replace a functional vehicle demo as one mesh
description: Error correction for vehicle replacement tasks: preserve functional parts, bindings, state managers, materials, tags, Object Sources, and RenderPass routing.
tags: [error-correction, vehicle, car, replacement, mesh, functional-demo, door, light, binding, render-pass]
---
Do Not Replace a Functional Vehicle Demo as One Mesh

MISTAKE
The assistant imports a new car asset, places it in the scene, and treats that as a completed replacement. The visible model may appear, but functional doors, lights, paint controls, glass routing, reflection, and DataContext-driven states are lost.

WHY IT IS WRONG
Functional vehicle demos are wired through many independent project items:
  - movable door/trunk/hood nodes
  - lamp and emissive material families
  - glass/window nodes
  - custom properties
  - triggers and SetProperty actions
  - state managers and transitions
  - bindings
  - tags and object sources
  - render pass routing

A single mesh cannot replace these contracts unless the feature requirements are explicitly reduced to a static model viewer.

CORRECT APPROACH
  1. Inspect the existing function contract.
  2. Classify imported vehicle parts by semantic role.
  3. Map imported parts onto existing functional anchors.
  4. Preserve or rebuild state managers, triggers, bindings, and material controls.
  5. Preserve render routing for opaque, transparent, reflection, and emissive paths.
  6. Verify each requested feature after replacement.

SAFE FAILURE
If the imported asset does not contain separate parts needed for the requested feature, report the blocker. For example, if all doors are fused into the body mesh, a door-open feature needs re-exported geometry or a manually separated hinge parent.
