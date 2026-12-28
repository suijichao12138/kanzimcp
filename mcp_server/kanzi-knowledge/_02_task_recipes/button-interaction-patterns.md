---
title: Recipe — button-driven interactions
description: Standard wiring for button clicks, toggle buttons, and gesture-driven state changes.
tags: [recipe, button, trigger, action, interaction, state-manager, toggle]
source: [plugin, docs]
kanzi_version: 4.1.0-alpha2
---
Button-Driven Interaction Patterns

WHEN TO USE
The user asked for a clickable button that does something — change a property, switch a state, open a panel, play an animation. This entry covers the three shapes you'll meet most often.

THE BUTTON 2D / BUTTON 3D TYPE
Button nodes emit built-in messages (`Button.Click`, `Button.Pressed`, `Button.Released`) that a Message Trigger can listen for. Empty Nodes do not. Always use a Button node type if you want click behaviour — the mistake of using an Empty Node "to add click support later" is the source of a large share of "my button doesn't work" reports.

PATTERN 1 — BUTTON SETS A PROPERTY
The button's click action writes a fixed value to a property somewhere else in the scene.

  1. create_node(node_type="Button 2D", node_name=..., parent_path=...)
  2. create_trigger(node_path=<button>, trigger_type="MessageTrigger",
                    message_type="Button.Click")
  3. create_trigger_action(trigger_path=<trigger>, action_type="Kanzi.SetPropertyAction")
  4. Configure the action:
     set_trigger_action_property(action_path=..., property="TargetItem",    value=<owner of property>)
     set_trigger_action_property(action_path=..., property="PropertyType",  value=<property name>)
     set_trigger_action_property(action_path=..., property="BypassValue",   value=<literal value>)

Two separate buttons (Open, Close) each write a different fixed value (true, false).

PATTERN 2 — TOGGLE BUTTON WITH ONE PROPERTY
A single button flips a bool between true and false.

  1. Create a `Toggle Button 2D` node instead of a plain `Button 2D`.
  2. Bind the toggle button's `Button.IsPressed` property to the bool property with `create_binding`.
     target expression: { ../ToggleButton/Button.IsPressed }

Or, with a plain Button 2D:

  1. Create the button and a Message Trigger (as pattern 1).
  2. Use SetPropertyAction with an expression that inverts the current value, if the action supports an expression argument. If not, fall back to pattern 1 with two buttons.

PATTERN 3 — BUTTON CHANGES STATE DIRECTLY
The click action puts a state manager into a named state, skipping the intermediate property.

  1. create_trigger_action(trigger_path=<trigger>, action_type="Kanzi.GoToStateAction")
  2. Point the action at the state manager's state you want to enter:
     set_trigger_action_property(action_path=..., property="TargetStateManager", value=<state manager>)
     set_trigger_action_property(action_path=..., property="TargetStateGroup",    value=<state group>)
     set_trigger_action_property(action_path=..., property="TargetState",         value=<state name>)

Use this when you don't need the property as a data channel for other consumers.

REQUIRED STATE MANAGER STRUCTURE
A state manager needs all of these to function:
  State Manager (resource or component)
  - State Group (container)
    - State A (sets some properties)
    - State B (sets some properties)
    - Transition: A -> B
    - Transition: B -> A

Missing a state group: the manager has no active scope.
Missing transitions: the manager can't switch. `manage_state_transition` is mandatory for bidirectional switching.

COMMON MISTAKES
  - Using Empty Node instead of Button — no click message is emitted.
  - Creating a Message Trigger but no Action — the trigger fires, nothing happens.
  - Creating an Action but not setting TargetItem / PropertyType / BypassValue — action has no target.
  - Creating a state manager with states but no transitions — cannot switch.
  - Creating only a one-way transition (A -> B but not B -> A) — the state machine reaches B and stays there.
  - Asking the user to configure action properties in Studio manually — the `manage_trigger` tool does this for you; use it.

VERIFICATION
After wiring, validate with:
  list_node_components(node_path=<button>)                         — confirms the trigger is attached
  list_trigger_details(trigger_path=<trigger>)                     — confirms the action is attached
  list_trigger_action_properties(action_path=<action>)             — confirms TargetItem / PropertyType / BypassValue are set
  list_state_transitions(state_group_path=<group>)                 — confirms both directions exist
