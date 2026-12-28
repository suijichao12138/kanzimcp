---
title: Guide — state manager and state transitions
description: How to create State Manager, State Groups, States, and configure State Transitions in Kanzi Studio.
tags: [guide, state-manager, state-group, state, transition, animation, ui]
source: [docs]
kanzi_version: "4.1.0"
---
STATE MANAGER AND STATE TRANSITIONS
===================================

WHEN TO USE
Use a State Manager when you need a node to have different visual appearances or
behaviors depending on application state. Common scenarios:

- **Button feedback** — toggle button (on/off), press/release visual states,
  hover highlighting.
- **Camera presets** — switch the scene camera between predefined viewpoints
  (e.g., front view, side view, top-down).
- **UI mode switching** — show/hide panels, change layouts, or enable/disable
  controls based on application mode.
- **Activity transitions** — Activity Hosts use a State Manager internally to
  animate transitions between Activities.
- **Cluster indicators** — drive gauge needles or indicator icons with a custom
  controller property.

If you only need to animate a single property over time, use an Animation Player
node component instead. If you need page-level navigation, use Activity Hosts or
Page Host.

HIERARCHY
A State Manager follows a strict three-level hierarchy:

```
State Manager (assigned to a node)
  └─ State Group 1 (defines a controller property, transitions)
       ├─ State A (contains state objects — property overrides)
       └─ State B (contains state objects — property overrides)
  └─ State Group 2 (independent controller property, own transitions)
       ├─ State X
       └─ State Y
```

- **State Manager** — the top-level resource. Assigned to a node via the node's
  `StateManager` property. One node can have one State Manager, but the State
  Manager can contain multiple State Groups.
- **State Group** — groups related states. Each State Group has its own
  *controller property* and its own set of transitions. Multiple State Groups
  allow independent state dimensions (e.g., one group for press state, another
  for enabled/disabled).
- **State** — a named snapshot of property overrides. Within a State Group,
  exactly one state is active at a time. A State can contain *state objects*
  that target child nodes via Target Object Path (e.g., `./Mesh`).
- **State Object** — sets properties of a specific child node for a given state.
  The Target Object Path is relative to the node that owns the State Manager.

CONTROLLING STATE CHANGES
There are two ways to trigger state transitions:

1. **Controller Property** — bind a property to the State Group. When the
   property value matches a state's configured value, the State Manager
   transitions to that state. Example: bind a project controller property such
   as ToggleButton.ToggleState; value 0 = Off state, value 1 = On state.

2. **State Manager Actions** — use `Go to State`, `Next State`, or
   `Previous State` actions in a trigger. These are dispatched via the
   `State Manager` message category. `Next State` / `Previous State` support
   loop mode and can be set to immediate (no animation) or animated.

CREATION STEPS (TOOL CALL SEQUENCE)

CASING — critical, mismatched casing is the #1 doom-loop cause for State Managers:
- `create_resource` and `delete_resource` use **Capitalized** `resource_type`:
  `"State Manager"`, `"State Group"`, `"State"`, `"State Object"`.
- `set_property`, `get_property`, `list_properties` use **lowercase** `resource_type`:
  `"state manager"`, `"state group"`, `"state"`, `"state object"`.
The same resource type is spelled differently across tools. Using the wrong casing is
rejected by the enum validator and triggers repeated retries. Always match the casing to
the tool. (`resource_category` for create_resource is `"State Managers"` — plural.)
- `set_property` takes its write value in the `value` argument — not a legacy property_value
  argument. Pass numbers as JSON numbers (`value=1`), not strings (`value="1"`).

Step 1 — Create the State Manager resource:
```
create_resource(
  resource_category="State Managers",
  resource_type="State Manager",
  resource_name="ButtonStateManager"
)
```

Step 2 — Create a State Group inside the State Manager:
```
create_resource(
  resource_category="State Managers",
  resource_type="State Group",
  resource_name="ToggleGroup",
  parent_resource_name="ButtonStateManager"
)
```

Step 3 — Create States inside the State Group:
```
create_resource(
  resource_category="State Managers",
  resource_type="State",
  resource_name="On",
  parent_resource_name="ToggleGroup"
)
create_resource(
  resource_category="State Managers",
  resource_type="State",
  resource_name="Off",
  parent_resource_name="ToggleGroup"
)
```

Step 4 — Assign the State Manager to a node (StateManager must be added first):
```
add_property(target_kind="node", node_path="RootPage/MyToggleButton", property_name="StateManager")
set_property(
  target_kind="node",
  node_path="RootPage/MyToggleButton",
  property_name="StateManager",
  value="ButtonStateManager"
)
```

Step 5 — Set the controller property TYPE on the State Group.

The State Group's controller attribute is `StateGroupControllerPropertyTypeReference`, and
its value is the NAME of a Property Type (the one that will drive state switching). Create
that Property Type first via `create_property`, then reference it by name. The example below
creates an int Property Type named `ToggleState`; replace it with whatever drives your states:
```
create_property(type="int", name="ToggleState", category="Custom Properties")

set_property(
  target_kind="resource",
  resource_name="ToggleGroup",
  resource_type="state group",
  parent_resource_name="ButtonStateManager",
  property_name="StateGroupControllerPropertyTypeReference",
  value="ToggleState"
)
```

WARNING — common doom-loop cause: never use the names `ControllerProperty` or
`ControllerPropertyValue`. They do not exist. Always use the real attribute
`StateGroupControllerPropertyTypeReference` on the State Group.

Step 6 — Set the controller property VALUE for each state.

Once Step 5 is done, every State automatically gains a property named after the Property
Type you created in Step 5. That exposed name is **project-qualified** — it takes the form
ProjectQualifier.PropertyTypeName (e.g. if your project qualifier is AITest and you created
ToggleState, the exposed property is AITest.ToggleState). Set THAT property on each State to
the value that activates it. For an int controller, On = 1, Off = 0. Pass numeric values as
JSON numbers, not strings:
```
# property_name here is the project-qualified name shown by list_properties on the State:
set_property(
  target_kind="resource",
  resource_name="On",
  resource_type="state",
  parent_resource_name="ToggleGroup",
  property_name="<Project>.<ControllerProperty>",   # e.g. AITest.ToggleState
  value=1
)
set_property(
  target_kind="resource",
  resource_name="Off",
  resource_type="state",
  parent_resource_name="ToggleGroup",
  property_name="<Project>.<ControllerProperty>",   # e.g. AITest.ToggleState
  value=0
)
```

Confirm the exposed property name with `get_property` / `list_properties` on the State
before setting it — it is the project-qualified Property Type name (`<Project>.<ControllerProperty>`),
NOT the bare name you passed to create_property.

Step 7 — Set property overrides in each state / state object (e.g. change opacity).

State objects are created with `create_resource(resource_type="State Object",
parent_resource_name="<State>")`. They hold the property overrides for the owner node while
that state is active. Record an override by `add_property` then `set_property` ON THE STATE
OBJECT.
```
set_property(
  target_kind="resource",
  resource_name="On",
  resource_type="state",
  parent_resource_name="ToggleGroup",
  property_name="Opacity",
  value=1.0
)
```

STATE TRANSITIONS
Transitions define how the State Manager animates between states. Without
transitions, state changes are instant.

The `manage_state_transition` tool handles transition creation:

```
manage_state_transition(
  action="create",
  node_path="RootPage/MyToggleButton",
  source_state="Off",
  target_state="On"
)
```

```
manage_state_transition(
  action="list",
  node_path="RootPage/MyToggleButton"
)
```

Transition properties are configured via `set_property` on the transition
resource:

| Property | Description | Example Value |
|---|---|---|
| `Duration` | Length of the transition in milliseconds | `300` |
| `AllowInterrupt` | Whether user input can interrupt the transition | `true` |
| `AlwaysFullTime` | After interruption, use full duration (not remaining time) | `false` |
| `StartTime` | Delay before the transition starts (ms) | `0` |
| `Direction` | `Unidirectional` or `Bidirectional` | `"Unidirectional"` |
| `EasingFunction` | Curve function for the transition | See easing functions below |
| `EasingMode` | `EaseIn`, `EaseOut`, or `EaseInOut` | `"EaseInOut"` |

EASING FUNCTIONS
Kanzi provides these easing functions for transitions:

| Function | Description | Configurable Parameters |
|---|---|---|
| Linear | Constant speed, no acceleration | None |
| Quadratic | t^2 curve | None |
| Cubic | t^3 curve | None |
| Quartic | t^4 curve | None |
| Quintic | t^5 curve | None |
| Sine | Sinusoidal curve | None |
| Exponential | Exponential curve | `Exponent` |
| Circle | Circular curve | None |
| Back | Overshoots then returns | `Amplitude` |
| Bounce | Bounce effect | None |
| Elastic | Elastic/spring oscillation | `Oscillations`, `Springiness` |
| Power | Custom power curve | `Power` |
| SmoothStep | Smooth Hermite interpolation | None |
| SmootherStep | Improved smooth interpolation | None |
| Step | No interpolation (discrete) | None |

Each easing function can be combined with `EasingMode`:
- **EaseIn** — applies the function as-is (slow start).
- **EaseOut** — applies the negative (slow end).
- **EaseInOut** — ease in for first half, ease out for second half.

CROSSFADING ANIMATIONS
When states contain Animation Player node components with the same name, the
State Manager automatically crossfades between the outgoing and incoming
animations over the transition duration. The crossfade uses a linear blend
regardless of the easing function configured on the transition.

STATE CHANGE LIFECYCLE
When a node transitions between states:

1. Unapplies the state being left, detaches that state's triggers.
2. Sends `StateManager::LeftStateMessage`.
3. Applies the new state, attaches that state's triggers.
4. Sends `StateManager::EnteredStateMessage`.

You can react to these messages with Message Trigger:
- `Entered State` — fires when the node enters a state.
- `Left State` — fires when the node leaves a state.

COMMON MISTAKES

1. **Forgetting to assign the State Manager to a node.** Creating the resource
   is not enough — you must set the node's `StateManager` property to the
   resource name.

2. **Missing parent_resource_name.** State Groups require
   `parent_resource_name` pointing to the State Manager; States require it
   pointing to their State Group. Omitting this is rejected up-front with a
   precise ValidationFailed.

3. **Wrong `resource_type` casing — the #1 doom-loop cause.** `create_resource` /
   `delete_resource` use Capitalized (`"State Group"`); `set_property` /
   `get_property` / `list_properties` use lowercase (`"state group"`). Mixing them
   up fails every call. Match the casing to the tool. (See CASING above.)

4. **Using fictional attribute names `ControllerProperty` / `ControllerPropertyValue`.**
   These do NOT exist. The controller attribute on the State Group is
   `StateGroupControllerPropertyTypeReference` (value = a Property Type name); the
   per-State controller value is set on the auto-exposed Property Type property.
   (See Step 5/6.)

5. **Setting the controller to `null` or omitting it.** Without a valid Property
   Type on `StateGroupControllerPropertyTypeReference`, the State Manager cannot
   switch. Create the Property Type first (Step 5), then reference it.

6. **Using the wrong argument name for the write value.** The `set_property` argument is
   `value` — not a legacy property_value argument. Also pass numbers as JSON numbers
   (`value=1`), not strings (`value="1"`) — a string "1" is rejected for an int property.

7. **Setting property overrides on the wrong target.** State objects can target
   child nodes via Target Object Path. If you set properties directly on the
   State Manager's owner node when you meant to target a child, the override
   applies to the wrong node.

8. **Conflicting transitions.** If you create both an "any to any" transition
   and specific state-to-state transitions, the specific transitions take
   precedence for those pairs. The default transition is used for all other
   pairs.

9. **Controller property type mismatch.** The Property Type referenced by
   `StateGroupControllerPropertyTypeReference` and the per-state controller values
   must agree in type. An int Property Type with float state values will not match.

10. **Overriding inherited properties.** Properties set in states override
   default, inherited, and local property values. If a state sets a property
   that is also controlled by a binding or animation, the state override takes
   precedence, which can cause unexpected behavior.
