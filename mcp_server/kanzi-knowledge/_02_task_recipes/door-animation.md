---
title: Recipe — animate a vehicle door open/close
description: Set up a Button-triggered open/close animation for a vehicle door using a bool property plus a state manager.
tags: [recipe, door, vehicle, animation, state-manager, button, trigger]
source: [plugin, docs]
kanzi_version: 4.1.0-alpha2
---
Door Open/Close Animation

WHEN TO USE
The user imported a vehicle model and wants a button to open/close a door, or the hood, trunk, or any other hinged panel. Same pattern applies — only the node path and rotation axis change per panel.

DATA FLOW
  Button press  →  Message Trigger  →  SetProperty Action  →  bool property (e.g. FL_Door_Open)  →  State Manager on the door node  →  Rotation transform on the door

STEPS

  1. Create the bool property that will drive the door state.
     create_property(type="bool", name="FL_Door_Open", category="Custom")

  2. Create the button the user will press.
     create_node(node_type="Button 2D", node_name="FL Door Button",
                 parent_path="<UI content path>")

  3. Create a Message Trigger on the button that listens for the click.
     create_trigger(node_path="<button path>",
                    trigger_type="MessageTrigger",
                    message_type="Button.Click")

  4. Create a SetProperty action on that trigger.
     create_trigger_action(trigger_path="<trigger path>",
                           action_type="Kanzi.SetPropertyAction")

  5. Point the action at the bool property and toggle its value.
     set_trigger_action_property(action_path=<action path>,
                                 property="TargetItem",
                                 value="<object owning the property>")
     set_trigger_action_property(action_path=<action path>,
                                 property="PropertyType",
                                 value="FL_Door_Open")
     set_trigger_action_property(action_path=<action path>,
                                 property="BypassValue",
                                 value="true")

     For a two-button setup (separate Open and Close buttons) use "true" and "false".
     For a single toggle button, bind the button to invert the property instead.

  6. Create a state manager on the door node.
     - Use `manage_node_component` on the door node to attach a state manager, or
     - Create a State Manager resource and assign it, depending on the project convention.

  7. Inside the state manager, create two states:
        Open    sets Node3D.LayoutTransformation with the door's hinge-open rotation (e.g. Y rotation 60 degrees)
        Closed  sets Node3D.LayoutTransformation with identity / closed rotation

  8. Create transitions between the states.
     create_state_transition(state_group_path=<...>,
                             start_state="Closed", end_state="Open", duration_ms=500)
     create_state_transition(state_group_path=<...>,
                             start_state="Open",   end_state="Closed", duration_ms=500)

  9. Bind the state manager's current state to the bool property.
     create_binding(target=<state manager current-state property>,
                    expression="{ ./FL_Door_Open ? 'Open' : 'Closed' }")

PITFALLS
  - Button 2D is required for the built-in `Button.Click` message. An Empty Node 2D with a MessageTrigger will not fire.
  - A state manager with only a state group and states but no transitions cannot switch states. `manage_state_transition` is mandatory.
  - Transitions are directional. Create both Closed→Open and Open→Closed; missing one leaves the door stuck after the first toggle.
  - The hinge axis depends on the mesh. On cars, front doors typically rotate around the Y axis (vertical hinge), but a boot / trunk lid usually rotates around X (horizontal hinge). Check the model.
  - If the door pivots around its centre instead of the hinge, the pivot is on the mesh, not the transform — ask the user to re-export with the pivot at the hinge, or introduce an Empty Node 3D parent positioned at the hinge and rotate the parent.

PARALLEL DOORS
For four doors, repeat steps 1-9 four times, once per door node (FL/FR/BL/BR). One bool property per door, one state manager per door node, one button per door. See the part-semantics entry for the naming conventions that help you find the four door nodes reliably.
