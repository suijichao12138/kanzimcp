---
title: Reference — node component catalog
description: Catalog of available node components in Kanzi Studio (ScrollView2D, Layout3D, Activity, Prefab View, etc.) with configuration properties.
tags: [reference, component, scroll-view, layout, activity, prefab-view, animation-player]
source: [docs]
kanzi_version: "4.1.0"
---
NODE COMPONENT CATALOG
======================

WHEN TO USE
Node components add behavior to existing nodes. Consult this reference when you
need to attach triggers, animations, input handling, or custom logic to a node.
Node components are attached via the `add_property` tool with
`target_kind="node_component"` or via `manage_trigger` for triggers.

Note: Some items commonly confused with node components are actually **node
types** (created with `create_node`), not components:

- ScrollView2D/3D, Layout2D/3D, Activity2D/3D, Prefab View 2D/3D — these are
  node types, not components.
- Render Pass — a resource type, not a node component.

The actual node component categories are: **Triggers**, **Animation Players**,
**Input Manipulators**, and **Custom Node Components**.

COMPONENT TYPES

TRIGGERS
Triggers react to messages, events, or property changes and execute actions when
conditions are met.

| Component Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Message Trigger | Intercepts messages produced by events (button click, animation start, etc.) | Message type filter; Set Message Handled flag; Conditions | React to button clicks, animation completion, navigation events |
| On Attached | Fires when the node is attached to the node tree | None | Initialize node state on creation, set default values |
| On Property Change | Fires when a specified property value changes on the node | Property type to watch | React to runtime property changes (visibility, layout) |
| On Timer | Fires repeatedly at a fixed time interval | Interval (milliseconds) | Polling, periodic updates, countdown timers, animation loops |
| Data Trigger | Monitors data source or property conditions and fires when expression is true | Target property or data source path; condition expression | Show/hide nodes based on data, activate Activities conditionally |

Tool call example — add a Message Trigger to a node:
```
manage_trigger(
  action="create",
  node_path="RootPage/MyButton",
  trigger_type="Kanzi.MessageTrigger",
  trigger_name="ClickHandler"
)
```

Tool call example — add a Timer trigger:
```
manage_trigger(
  action="create",
  node_path="RootPage",
  trigger_type="Kanzi.TimerTrigger",
  trigger_name="UpdateTimer"
)
```

ANIMATION PLAYERS
Animation players animate properties or interpolate values over time.

| Component Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Animation Player | Plays and controls keyframe animations | AnimationClip (resource reference); Mode (Forward/Reverse/PingPong); PlaybackRate; ClipDuration | Timeline animation playback, UI transitions |
| Float Value Accumulator | Increments a float property value over time or per frame | TargetProperty; Increment; Direction; AccumulationMode | Continuous value changes (spinning indicators, counters) |
| Int Value Accumulator | Increments an integer property value over time or per frame | TargetProperty; Increment; Direction; AccumulationMode | Integer counters, step-based progress |
| Property Driven Animation Player | Uses a property value (instead of time) to control animation position | AnimationClip; DrivenProperty | Progress-linked animations (speed gauge, fill level) |
| Property Target Interpolator | Smoothly interpolates current value toward a dynamic target | TargetProperty; TargetValue; InterpolationDuration | Smooth position/opacity transitions without pre-authored clips |
| Property Target Easing Interpolator | Like the interpolator, but applies an easing function | TargetProperty; TargetValue; InterpolationDuration; EasingFunction | Natural-feeling transitions with acceleration/deceleration |

Tool call example — add an Animation Player:
```
add_property(
  target_kind="node",
  node_path="RootPage/MyNode",
  property_name="AnimationPlayer"
)
```

Then set its animation clip:
```
set_property(
  target_kind="node_component",
  node_path="RootPage/MyNode",
  component_name="AnimationPlayer",
  property_name="AnimationClip",
  property_value="MyAnimationClip"
)
```

INPUT MANIPULATORS
Input manipulators enable gesture and input recognition for nodes.

| Component Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Click Manipulator | Enables click/tap interaction | RecognizedGestures; LongPressTimeout | Button clicks, item selection |
| Key Manipulator | Sets keys for navigation and focus behavior | Key bindings; FocusChain | Keyboard navigation, shortcut keys, focus management |
| Long-Press Manipulator | Detects long-press gestures | LongPressTimeout; MaximumMovement | Context menus, item deletion |
| Multi-Click Manipulator | Detects double-click / multi-click gestures | ClickCount; ClickTimeout | Double-click to open, multi-click actions |
| Navigation Manipulator | Directional navigation via keys | Navigation key mappings | Arrow-key navigation between UI elements |
| Pan Manipulator | Detects pan/drag gestures | RecognitionThreshold; MaximumPointers | Drag to scroll, move objects |
| Drag-And-Drop Manipulator | Enables drag-and-drop interaction | DragBeginThreshold; DataFormat | Reorder lists, move items between containers |
| Pinch Manipulator | Detects pinch (zoom) gestures | ScaleThreshold; MinimumPointers | Zoom in/out on images or maps |
| Rotation Manipulator | Detects rotation gestures | RotationThreshold | Rotate objects, knob controls |
| Swipe Manipulator | Detects swipe gestures in a direction | RecognitionThreshold; Direction | Swipe to dismiss, page navigation |

Tool call example — add a Click Manipulator:
```
add_property(
  target_kind="node",
  node_path="RootPage/MyButton",
  property_name="ClickManipulator"
)
```

CUSTOM NODE COMPONENTS
Custom node components are isolated pieces of logic implemented in a Kanzi
Engine plugin and attachable to any node. They are code-defined and not
creatable through the standard tool interface.

| Component Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Custom Node Component | User-defined logic implemented in a Kanzi Engine plugin | Defined by the plugin implementation | Project-specific behavior, reusable custom logic |

RELATED NODE TYPES (NOT COMPONENTS)
The following are commonly referenced alongside node components but are
**node types** created via `create_node`, not components:

| Node Type | Category | Description |
|---|---|---|
| ScrollView2D / ScrollView3D | Scroll | Input plane that enables scroll and zoom gestures on child content |
| Stack Layout 2D / Stack Layout 3D | Layout | Arranges children in a single row or column |
| Grid Layout 2D / Grid Layout 3D | Layout | Arranges children in a grid with rows and columns |
| Dock Layout 2D / Dock Layout 3D | Layout | Docks children to edges (Top, Bottom, Left, Right, Fill) |
| Flow Layout 2D / Flow Layout 3D | Layout | Wraps children along a line; wraps to next line when space runs out |
| Trajectory Layout 2D / Trajectory Layout 3D | Layout | Arranges children along a Trajectory resource path |
| Content Layout 2D / Content Layout 3D | Layout | Base layout node for single-child content |
| Activity2D / Activity3D | Activity | A UI task unit (visual or non-visual) managed by an Activity Host |
| Exclusive Activity Host 2D / 3D | Activity | Only one child Activity active at a time |
| Data-Driven Exclusive Activity Host 2D / 3D | Activity | Exclusive host driven by a data source index |
| Parallel Activity Host 2D / 3D | Activity | Multiple Activities active simultaneously |
| Prefab View 2D / Prefab View 3D | Prefab | Instantiates a node prefab at runtime |
| Prefab Placeholder 2D / Prefab Placeholder 3D | Prefab | Placeholder that a prefab template fills |

COMMON MISTAKES

1. **Confusing node types with node components.** ScrollView2D, Layout nodes,
   Activity nodes, and Prefab View nodes are node types — create them with
   `create_node`, not by adding a component.

2. **Adding multiple animation players with the same name.** When a State
   Manager crossfades animations, it matches by Animation Player name. Having
   duplicate names across states can cause unintended crossfading.

3. **Forgetting to set the animation clip on an Animation Player.** Adding an
   Animation Player component without setting its `AnimationClip` property
   results in a no-op.

4. **Adding input manipulators to nodes that already handle input.** Button
   nodes have built-in click handling. Adding a Click Manipulator on top can
   cause duplicate event handling or conflicts.

5. **Missing trigger conditions.** A Message Trigger without conditions fires
   for every message of that type. Use Conditions to filter for specific message
   arguments (e.g., a specific state name in `EnteredStateMessage`).

6. **Not connecting trigger actions.** A trigger without actions does nothing.
   After creating a trigger, always add at least one action (e.g., `Set Property`,
   `Go to State`, `Write Log`).
