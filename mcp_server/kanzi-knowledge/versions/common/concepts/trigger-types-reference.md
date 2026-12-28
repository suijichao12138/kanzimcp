---
title: Reference — trigger types catalog
description: Complete catalog of built-in trigger types in Kanzi Studio with parameters and usage patterns.
tags: [reference, trigger, interaction, event, message, property-trigger, timer]
source: [docs]
kanzi_version: "4.1.0"
---
TRIGGER TYPES CATALOG
=====================

WHEN TO USE
Consult this reference when you need to select the correct trigger type for an interaction scenario.
The `manage_trigger` tool creates triggers and uses `trigger_type` to identify which type to create.
Use `manage_trigger(action="list_types", category="trigger_types")` to enumerate available types at runtime.

TRIGGER TYPE NAME FORMAT
All trigger types use the `Kanzi.<TypeName>` metaclass naming convention.
When calling `manage_trigger(action="create", trigger_type=...)`, pass the full metaclass name.
Node-specific message triggers (Button, Activity, etc.) are created as `Kanzi.MessageTrigger` with
the message type set separately via the trigger's message filter settings.

==============================
GENERAL TRIGGERS
==============================
These triggers can be used with any node.

| Trigger Type Name | Display Name | Description | Key Parameters | Typical Use |
|---|---|---|---|---|
| `Kanzi.MessageTrigger` | Message Trigger | Intercepts a message sent by this node or its descendants during tunneling or bubbling. | Message type to listen for; Set Message Handled flag; optional conditions | React to button clicks, animation completion, navigation events, any node message |
| `Kanzi.DataTrigger` | Data Trigger | Monitors changes in properties and data source values. Fires when the condition expression evaluates to true. | Target property or data source path; condition expression | Show/hide nodes based on data, activate Activities conditionally, apply styles when a value changes |
| `Kanzi.OnPropertyChangedTrigger` | On Property Change | Fires when the value of a specified property changes on the node. | Property type to watch | React to runtime property changes (e.g., visibility, layout changes) |
| `Kanzi.OnAttachedTrigger` | On Attached | Fires when Kanzi attaches the node to the node tree. | None | Initialize node state on creation, write debug logs, set default values |
| `Kanzi.TimerTrigger` | On Timer | Fires repeatedly at a fixed time interval. | Interval (milliseconds) | Polling, periodic updates, countdown timers, animation loops |

Tool call example — create a message trigger that listens for Button.Click:
```
manage_trigger(
  action="create",
  node_path="RootPage/MyButton",
  trigger_type="Kanzi.MessageTrigger",
  trigger_name="ClickTrigger"
)
```

Tool call example — create a Data Trigger:
```
manage_trigger(
  action="create",
  node_path="RootPage/StatusNode",
  trigger_type="Kanzi.DataTrigger",
  trigger_name="VisibilityTrigger"
)
```

Tool call example — create a Timer trigger:
```
manage_trigger(
  action="create",
  node_path="RootPage",
  trigger_type="Kanzi.TimerTrigger",
  trigger_name="UpdateTimer"
)
```

==============================
ACTIVITY TRIGGERS
==============================
These triggers are available on Activity nodes. They are message-based triggers created as
`Kanzi.MessageTrigger` with specific message types, or are automatically available when the
node is an Activity.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Activated | Fires when an Activity becomes active. | Play entry animations, initialize Activity state |
| Activating | Fires while an Activity is in the activating state (during transition in). | Show loading indicators, prepare resources |
| Deactivated | Fires when an Activity becomes deactivated. | Clean up state, stop animations |
| Deactivating | Fires while an Activity is in the deactivating state (during transition out). | Play exit animations, save transient data |
| Status Changed | Fires when the Activity Status property value changes. | React to any status transition |

ACTIVITY HOST TRIGGERS

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Activity Prefab Attached | Fires when an Activity Host attaches the prefab of the activated Activity. | Initialize dynamically loaded content |
| Activity Prefab Detached | Fires when an Activity Host detaches the prefab of the deactivated Activity. | Clean up detached content |

==============================
ANIMATION TRIGGERS
==============================
These triggers react to Animation Player messages. Created as `Kanzi.MessageTrigger` listening
for the appropriate animation message type.

| Trigger Display Name | Description | Key Parameters | Typical Use |
|---|---|---|---|
| Completed | Fires when an Animation Player plays an animation to the end. | Animation Player reference | Chain animations, trigger next action after animation finishes |
| Started | Fires when an Animation Player starts playback. | Animation Player reference | Log animation start, synchronize UI state |
| Stopped | Fires when an Animation Player stops playback. | Animation Player reference | Reset state after manual stop |

==============================
BUTTON NODE TRIGGERS
==============================
These triggers are available on Button 2D and Button 3D nodes. They are message-based triggers
created as `Kanzi.MessageTrigger` with specific button message types.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Button: Click | Fires when the user presses and releases the button while the pointer remains in the button area. | Primary button action, navigation, state changes |
| Down | Fires when the user presses down the button. | Visual feedback on press |
| Cancel | Fires when the user moves the pointer outside the button after pressing, or when a Long Press triggers. | Reset visual press state |
| Enter | Fires when the pointer enters or re-enters the button area during a press. | Hover/press visual feedback |
| Leave | Fires when the pointer leaves the button area or the press is released. | Reset hover state |
| Long Press | Fires when the user holds the button pressed for the Hold Interval duration. | Context menu, alternative action |

Tool call example — wire a Button click:
```
manage_trigger(
  action="create",
  node_path="RootPage/MyButton",
  trigger_type="Kanzi.MessageTrigger",
  trigger_name="ButtonClick"
)
// The message type filter is configured to Button.Click via trigger settings.
```

==============================
FOCUS TRIGGERS
==============================
These triggers handle focus events. Created as `Kanzi.MessageTrigger` with focus-related message types.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Focus Gained | Fires when the node receives focus. | Highlight focused element, play focus animation |
| Focus Lost | Fires when the node loses focus. | Remove focus highlight |
| About To Gain Focus | Fires before the node receives focus. | Pre-focus preparation |
| About To Lose Focus | Fires before the node loses focus. | Validation before focus leaves |
| Focus Entered Focus Scope | Fires on a focus scope node when a child node in that scope receives focus. | Track focus within a scope |
| Focus Left Focus Scope | Fires on a focus scope node when a child node in that scope loses focus. | Detect empty scope |
| Input Outside Overlay | Fires on the foremost overlay focus scope when input occurs outside that overlay. | Close overlay on outside click |
| Overlay Brought To Front | Fires when an overlay focus scope is brought to the front. | Activate overlay logic |
| Overlay Gained Focus | Fires on an overlay focus scope when a node in that overlay receives focus. | Track overlay focus |
| Overlay Lost Focus | Fires on an overlay focus scope when a node in that overlay loses focus. | Detect overlay defocus |
| Overlay Sent To Back | Fires when an overlay focus scope is sent to the back. | Deactivate overlay logic |

==============================
INPUT MANIPULATOR TRIGGERS
==============================
Input manipulator triggers require the corresponding manipulator component to be added to the node first.
Use `manage_node_component(action="create")` to add the manipulator, then create a `Kanzi.MessageTrigger`
to listen for its messages.
IMPORTANT: The node must have the Hit Testable property enabled to receive input.

CLICK MANIPULATOR TRIGGERS
Add `Kanzi.ClickManipulatorComponent` to the node first.
Cannot be used with Button and Toggle Button nodes (they handle clicks natively).

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Click | Fires on press + release within the node area (no other gesture recognized). | Basic tap/click interaction on custom nodes |
| Begin | Fires when the user presses the node. | Press visual feedback |
| Cancel | Fires when click is canceled (pointer leaves, focus lost, or long press overrides). | Reset press state |
| Enter | Fires when pointer enters node area during a press. | Visual hover-like feedback |
| Leave | Fires when pointer leaves node area or press ends. | Reset visual state |

Tool call example — add click support to an Empty Node 2D:
```
manage_node_component(
  action="create",
  node_path="RootPage/MyClickableNode",
  component_type="Kanzi.ClickManipulatorComponent"
)
manage_trigger(
  action="create",
  node_path="RootPage/MyClickableNode",
  trigger_type="Kanzi.MessageTrigger",
  trigger_name="ClickTrigger"
)
```

DRAG-AND-DROP MANIPULATOR TRIGGERS
Add `Kanzi.DragAndDropManipulatorComponent` to the node first.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Drag and Drop Started | Fires when the user presses long enough for the drag gesture to be recognized. | Initialize drag visual, show drag indicator |
| Drag and Drop Moved | Fires while the user drags the node. | Update position, show drop target highlight |
| Drag and Drop Finished | Fires when the user lifts finger/mouse to end the drag. | Finalize drop, execute drop action |
| Drag and Drop Canceled | Fires when focus moves away during the drag gesture. | Cancel drag, reset position |

KEY MANIPULATOR TRIGGERS
Add `Kanzi.KeyManipulatorComponent` to the node first.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Key Pressed | Fires when the user presses a specific key. | Keyboard shortcuts, game controls |
| Key Released | Fires when the user releases a specific key. | Stop continuous action on key release |
| Key Canceled | Fires when a key press gesture is canceled. | Reset key state |

LONG-PRESS MANIPULATOR TRIGGERS
Add `Kanzi.LongPressManipulatorComponent` to the node first.
Cannot be used with Button and Toggle Button nodes.

| Trigger Display Name | Description | Key Parameters | Typical Use |
|---|---|---|---|
| Long Press | Fires after holding for Long Press Duration (default 500 ms). | Long Press Duration (ms) | Context menus, edit mode entry |
| Long Press Cancel | Fires when focus moves away during the long-press gesture. | None | Reset visual state |

MULTI-CLICK MANIPULATOR TRIGGERS
Add `Kanzi.MultiClickManipulatorComponent` to the node first.
Cannot be used with Button and Toggle Button nodes.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Multi-Click | Fires when the user clicks multiple times in the node area. | Double-click/tap actions |
| Intermediate Click | Fires on each click before the target click count is reached. | Visual feedback during multi-click |
| Multi-Click Canceled | Fires when focus moves away during the multi-click gesture. | Reset multi-click state |

NAVIGATION MANIPULATOR TRIGGERS
Add `Kanzi.NavigationManipulatorComponent` to the node first.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Key Navigation Started | Fires when a navigation key is pressed (arrow keys, tab). | Start focus navigation |
| Key Navigation Finished | Fires when a navigation key is released. | End focus navigation |
| Key Navigation Canceled | Fires when the navigation key gesture is canceled. | Cancel navigation |

PAN MANIPULATOR TRIGGERS
Add `Kanzi.PanManipulatorComponent` to the node first.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Pan Started | Fires when the user clicks a node but has not yet dragged. | Initialize pan gesture |
| Pan Moved | Fires while the user moves a node with the pan gesture. | Update position, scroll content |
| Pan Finished | Fires when the user releases the mouse button to end the pan. | Finalize pan position, snap to grid |
| Pan Canceled | Fires when focus moves away during the pan gesture. | Cancel pan, restore position |
| Pan Entered | Fires when the pan gesture enters the node area. | Show visual feedback |
| Pan Left | Fires when the pan gesture leaves the node area. | Reset visual feedback |

PINCH MANIPULATOR TRIGGERS
Add `Kanzi.PinchManipulatorComponent` to the node first.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Pinch Started | Fires when the user touches the node with two fingers. | Initialize zoom/rotation |
| Pinch Moved | Fires while the user zooms or rotates with the pinch gesture. | Update scale/rotation |
| Pinch Finished | Fires when the user lifts fingers to end the pinch. | Finalize zoom level |
| Pinch Canceled | Fires when focus moves away during the pinch gesture. | Cancel zoom/rotation |

==============================
LIST BOX TRIGGERS
==============================
These triggers are available on List Box nodes. They are message-based triggers created as
`Kanzi.MessageTrigger` with list box message types.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| List Box: Item Selected | Fires when the user selects an item in a list box. | Navigate on selection, update detail view |
| List Box: Item Loaded | Fires when a list box item is created and loaded into memory. | Initialize item appearance |
| List Box: Item Unloaded | Fires when a list box item is unloaded from memory. | Clean up item resources |
| List Box: Scrolled | Fires whenever a list box scrolls. | Parallax effects, update visible range |
| List Box: Scroll Started | Fires when list box scrolling starts. | Show scroll indicator |
| List Box: Scroll Finished | Fires when list box scrolling ends. | Hide scroll indicator |
| List Box: User Scroll Started | Fires when the user starts to scroll a list box. | Distinguish user vs programmatic scroll |
| List Box: User Scroll Finished | Fires when the user stops scrolling a list box. | Snap to item, load more data |
| List Box: Target Changed | Fires when the scroll target changes (e.g., item selection causes auto-scroll). | Synchronize with scroll target |

==============================
STATE MANAGER TRIGGERS
==============================
These triggers react to state manager state changes. Created as `Kanzi.MessageTrigger` with
state manager message types.

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Entered State | Fires when the state manager enters a state. | React to state entry, trigger animations |
| Left State | Fires when the state manager leaves a state. | Clean up on state exit |
| Transition Finished | Fires when the state manager completes a state transition. | Chain actions after transition completes |
| Transition Started | Fires when the state manager starts a state transition. | Synchronize UI with transition start |

==============================
PAGE TRIGGERS (DEPRECATED)
==============================
NOTE: Page and Page Host nodes are deprecated. Use Activity and Activity Host nodes instead.

| Trigger Display Name | Description |
|---|---|
| Page Activated | Fires when a Page or Page Host node becomes active. |
| Page Deactivated | Fires when a Page or Page Host node becomes inactive. |
| Page Navigation Started | Fires when a Page Host starts navigating to a page. |
| Page Navigation Finished | Fires when a Page Host finishes navigating to a page. |

==============================
PREFAB TRIGGERS
==============================

| Trigger Display Name | Description | Typical Use |
|---|---|---|
| Asynchronous Load Completed | Fires when asynchronous loading of resources from a prefab has finished. | Start using loaded prefab content |

==============================
COMMON MISTAKES

  - Using Kanzi.MessageTrigger without setting the message type filter — the trigger fires but
    never matches any message. Always configure which message type to listen for.

  - Adding a Click Manipulator to a Button node — Button nodes handle clicks natively. Adding
    a ClickManipulatorComponent creates a conflict. Use the Button's built-in triggers instead.

  - Forgetting to enable Hit Testable on nodes with input manipulators — the node cannot receive
    any touch/click events. Set Hit Testable = true on the node.

  - Creating a DataTrigger with no condition expression — the trigger never fires. Data Triggers
    require a condition to evaluate.

  - Using ApplyPropertyAction or ApplyActivationAction outside a DataTrigger — these actions only
    work inside Data Triggers and are automatically reverted when the condition becomes false.

  - Creating a trigger on a node that does not emit the expected message type — e.g., creating a
    "Button: Click" trigger on an Empty Node 2D. The node must be a Button type or have the
    appropriate manipulator component added first.

  - Confusing trigger_type with message_type — trigger_type selects the trigger mechanism
    (e.g., `Kanzi.MessageTrigger`, `Kanzi.DataTrigger`), while message_type selects which specific
    message the trigger listens for (e.g., `Button.Click`, `AnimationPlayer.Completed`).

  - Not adding a manipulator component before creating manipulator triggers — Key, Click, Pan,
    Pinch, Long-Press, Multi-Click, Drag-And-Drop, and Navigation manipulators must be added as
    node components first via `manage_node_component(action="create")`.

RELATED ENTRIES
  query_knowledge: Recipe — button-driven interactions
  query_knowledge: Render pass reference
