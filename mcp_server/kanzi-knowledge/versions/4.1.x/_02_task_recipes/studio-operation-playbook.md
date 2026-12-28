---
title: Recipe — autonomous operation playbook
description: Discover → plan → mutate → verify workflow for multi-step Studio operations, with decision trees for common failure modes.
tags: [recipe, playbook, workflow, discovery, verification, decision-tree, failure]
source: [curated, plugin]
kanzi_version: 4.1.0-alpha2
---
Autonomous Studio Operation Playbook

PURPOSE
When a user's request requires more than one or two tool calls, a structured approach beats ad-hoc. This playbook is the discover → plan → mutate → verify cycle, applied to Kanzi Studio, with decision trees for the three most common "it didn't work" cases.

PHASE 1 — DISCOVERY (read-only)
Before writing anything, build a mental model of the project. None of this mutates state.

  get_selected_item                       — what the user is currently looking at in Studio
  list_properties(target_kind='node', <path>)(<path>)             — properties on a specific node
  list_node_components(<path>)             — triggers, state managers, other components attached
  list_bindings(<path>)                    — bindings on a node
  list_material_types                      — available material types in the project
  list_property_types                      — custom properties defined in the project
  list_properties(target_kind='resource', <resource>)(<resource>)     — properties on a resource

For large projects, the detailed message panel is your friend — it shows every tool call. If you realize you're guessing names, stop and discover them first.

PHASE 2 — PLAN
Before calling any mutating tool, state your intent in one sentence and your steps as a list. The user can intervene if your plan is wrong, saving undo work.

If the task involves:
  - A state machine → read the button-interaction-patterns and door-animation recipes first.
  - Rendering → call `query_knowledge(query="render pass reference")` for the current reference.
  - Shaders → call `query_knowledge(query="shader reference")` for the current reference.
  - 3D import → call `query_knowledge(query="3D asset import")` for the current workflow.
  - Unknown domain → call `query_knowledge` with a 1-2 word query before guessing.

PHASE 3 — MUTATE
Execute your plan one step at a time. Verify after each non-trivial step (see validation-playbook entry).

Prefer tool calls that do configuration in one shot over creating empty containers and filling them in separately. `manage_trigger` in the same turn as `manage_trigger` prevents orphaned, unconfigured actions that look correct on paper but do nothing.

PHASE 4 — VERIFY
At minimum, verify the three things the user cares about most:
  1. The thing they asked for exists (a new node, a wired trigger, a set property).
  2. The wiring reaches the outcome (the button actually changes the property, the binding actually drives the visual).
  3. The preview shows what they expected.

For anything visible, the Preview is authoritative; ask the user to confirm.

DECISION TREE — BLACK OR INVISIBLE 3D OBJECT
  1. Does the object have a material assigned?
     - get_property(target_kind='node')(<object path>, "Node3D.Material") — should point to a material resource.
     - If null, assign one with set_property(target_kind='node').
  2. Is the material's MaterialType sensible?
     - get_property(target_kind='resource')(<material>, "MaterialType")
     - For imports that fall back to a type that doesn't render (e.g. no diffuse), swap to SmartPhong or SmartPhysicallyBased.
  3. Is there a light in the scene?
     - Most material types need a light. `Unlit` is the exception.
  4. Is the camera pointing at the object?
     - See spatial-reasoning-guide.

DECISION TREE — GREY OR EMPTY PREVIEW
  1. Is the viewport wired to the scene?
     - Viewport2D.Camera must be set, and the Camera must be inside the Scene (or referenced from it).
  2. Is the render pass assigned?
     - Viewport2D.RenderPassPrefab must point to a valid render-pass prefab.
  3. Does the render pass actually draw the scene?
     - See render-pass-quickstart.

DECISION TREE — TRIGGER FIRES BUT NOTHING HAPPENS
  1. Does the action exist?
     - list_trigger_details(<trigger>) — should show at least one action.
  2. Is the action configured?
     - list_trigger_action_properties(<action>) — TargetItem, PropertyType, BypassValue should all have non-empty values.
  3. Does the target property exist on the target item?
     - get_property(target_kind='node') against the target with the named property — should succeed.

DON'T-DO LIST
  - Don't save the project without the user's confirmation. `save_project` persists your experimental changes.
  - Don't claim done based on tool return codes alone — verify (see validation-playbook).
  - Don't make more than a couple of changes per iteration when the outcome is visual — you lose causal attribution.
  - Don't `delete_*` until you've confirmed with the user that the target is safe to delete. Use `find_resource_usages` to check whether other resources reference it.

CLEANUP
If this was an experimental session and the user wants the project back to its starting state:
  - delete_node / delete_resource for everything you created.
  - remove_property(target_kind='node') / remove_property(target_kind='resource') for anything you added.
  - `undo` is often faster than targeted deletion for short experiments.
