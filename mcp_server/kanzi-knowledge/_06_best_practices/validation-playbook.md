---
title: Change validation playbook
description: How to verify a Studio change took effect — property checks, Preview inspection, binding inspection, and undo-safe iteration.
tags: [validation, verify, preview, binding, undo, workflow, best-practice]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Change Validation Playbook

PURPOSE
After making a change in Kanzi Studio, confirm the change actually took effect before claiming the task is done or moving on to the next step. The plugin gives you several read-back paths — this entry lists them in the order you should reach for.

TIERED VERIFICATION
Validate at the cheapest layer that answers the question, then stop.

Tier 1 — Read the property back.
  get_property(target_kind='node') / get_property(target_kind='prefab') / get_property(target_kind='resource')
  get_trigger_action_property / get_node_component_property
  list_properties(target_kind='node') (shows everything currently set, not just values you asked about)

  Use when: you wrote a value with `set_*_property` and want to confirm the write landed.
  Caveats: some properties (notably Node3D.LayoutTransformation) may return null even after a successful set — fall back to Tier 2.

Tier 2 — Ask the user to look at the Preview.
  The Studio Preview is the source of truth for anything visible (framing, colour, brightness, animation).

  Use when: you changed a transform, material, shader, render pipeline, or anything else whose result is inherently visual, and a Tier 1 readback is unavailable or returned a misleading value.
  How: say what you expect to see, and what it should look like if the change worked. "The car should appear about a third smaller in the frame. If it looks the same, the camera's parent might have a rotation overriding ours — can you check?"

Tier 3 — Inspect related state.
  list_bindings             — are expected bindings present on the node?
  list_node_components      — are triggers / state managers / components attached?
  list_state_transitions    — is the state machine actually wired?
  list_trigger_details      — did the trigger get its actions and targets?

  Use when: behaviour is missing and you need to confirm the upstream wiring exists before investigating value errors.

INCREMENTAL COMMIT
For multi-step tasks, verify after each small step rather than at the end. A five-step chain with an error in step 3 is easier to diagnose if you confirmed steps 1 and 2 individually.

UNDO-SAFE EXPLORATION
`undo` is available. If you are trying alternatives (two different material types, two camera positions), mention that an `undo` is easy to recover if the user prefers the first attempt. For experimental work, prefer:
  1. Note the property you are about to change.
  2. Make the change.
  3. Verify.
  4. If wrong: `undo` and try the alternative, rather than layering more changes on top.

NEGATIVE RESULTS
If a verification step shows the change didn't land:
  1. Don't immediately re-apply the same change — diagnose first.
  2. Check spelling and capitalization on property names.
  3. Check the node path resolves (spelling, correct ancestor chain).
  4. Check for an auto-add quirk (see property-discovery entry).
  5. If values changed but the preview didn't, look for a parent transform or a binding that overrides the property you set.

WHAT NOT TO DO
Do not claim "done" just because a tool returned no error. A write can succeed (no exception, no tool error) on a property that Studio silently ignores for a node of the wrong type. The tool result telling you the write succeeded is not the same as the value being in effect — verify.
