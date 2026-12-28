---
title: Reference — trigger action types catalog
description: Complete catalog of built-in action types for Kanzi Studio triggers with parameters.
tags: [reference, trigger-action, action, set-property, play-animation, script, state-change]
source: [docs]
kanzi_version: "4.1.0"
---
TRIGGER ACTION TYPES CATALOG
============================

WHEN TO USE
Consult this reference when you need to select the correct action type to add to a trigger.
The `manage_trigger` tool adds actions with `action="add_action"` and uses `action_type` to
identify which action to create. Use `manage_trigger(action="list_types", category="action_types")`
to enumerate available action types at runtime.

ACTION TYPE NAME FORMAT
All action types use the `Kanzi.<TypeName>` metaclass naming convention.
When calling `manage_trigger(action="add_action", action_type=...)`, pass the full metaclass name.

==============================
GENERAL ACTIONS
==============================
These actions can be used in any trigger type.

| Action Type Name | Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|---|
| `Kanzi.SetPropertyAction` | Set Property | Sets a property to a specified value. | TargetItem, PropertyType, TargetPropertyAttribute, ValueFrom, PropertyValue | Change visibility, position, color, or any property on any node |
| `Kanzi.WriteLogAction` | Write Log | Writes a message to the Kanzi Studio Log window. | LogText | Debug triggers, trace execution flow during development |
| `Kanzi.ExecuteLuaAction` | Run Lua Script | Executes a Lua script defined in the Lua Script property. | LuaScript (source code text) | Complex logic that cannot be expressed with other actions |
| `Kanzi.DispatchMessageAction` | Dispatch Message | Dispatches a message of a specified type to a specified target node. | MessageType, RoutingTarget, RoutingTargetLookupProperty | Navigate pages, trigger state changes, communicate between nodes |
| `Kanzi.MoveFocusAction` | Move Focus | Transfers focus from the currently focused item to the next focusable item in the focus navigation chain. | FocusDirection | D-pad navigation, tab navigation |
| `Kanzi.TrySetFocusAction` | Try Set Focus | Transfers focus to any specified focusable item in a node tree. | TargetItem (node reference) | Direct focus to a specific node after an event |

Tool call example — Set Property action (change node width on click):
```
manage_trigger(
  action="add_action",
  node_path="RootPage/MyButton",
  trigger_name="ClickTrigger",
  action_type="Kanzi.SetPropertyAction",
  action_properties={
    "TargetItem": "RootPage/TargetNode",
    "PropertyType": "Node.Width",
    "TargetPropertyAttribute": "WholeProperty",
    "ValueFrom": "Fixed",
    "PropertyValue": 500.0
  }
)
```

Tool call example — Write Log action:
```
manage_trigger(
  action="add_action",
  node_path="RootPage/MyButton",
  trigger_name="ClickTrigger",
  action_type="Kanzi.WriteLogAction",
  action_properties={
    "LogText": "Button was clicked"
  }
)
```

Tool call example — Dispatch Message action (Go To State):
```
manage_trigger(
  action="add_action",
  node_path="RootPage/MyButton",
  trigger_name="ClickTrigger",
  action_type="Kanzi.DispatchMessageAction",
  action_properties={
    "MessageType": "Message.StateManager.GoToState",
    "RoutingTarget": "RootPage/StateManagerNode"
  }
)
```

Tool call example — Try Set Focus action:
```
manage_trigger(
  action="add_action",
  node_path="RootPage/MyButton",
  trigger_name="ClickTrigger",
  action_type="Kanzi.TrySetFocusAction",
  action_properties={
    "TargetItem": "RootPage/MainContent/FirstInput"
  }
)
```

==============================
APPLY ACTIONS (DATA TRIGGER ONLY)
==============================
These actions can ONLY be used inside a `Kanzi.DataTrigger`. They are automatically reverted when
the Data Trigger's condition expression no longer evaluates to true.

| Action Type Name | Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|---|
| `Kanzi.ApplyPropertyAction` | Apply Property Action | Sets a property to a value for as long as the condition is true. When the condition becomes false, reverts to the previous value. | TargetItem, PropertyType, PropertyValue | Conditional visibility, dynamic styling based on data |
| `Kanzi.ApplyActivationAction` | Apply Activation Action | Keeps an Activity node activated for as long as the condition is true. Rolls back to the previous state when the condition becomes false. | TargetItem (Activity node reference) | Data-driven Activity activation, show/hide panels based on state |

Tool call example — Apply Property Action in a DataTrigger:
```
manage_trigger(
  action="add_action",
  node_path="RootPage/StatusNode",
  trigger_name="VisibilityTrigger",
  action_type="Kanzi.ApplyPropertyAction",
  action_properties={
    "TargetItem": "RootPage/WarningIcon",
    "PropertyType": "Node.Visible",
    "PropertyValue": true
  }
)
```

IMPORTANT: Apply actions are automatically managed — do NOT use them outside Data Triggers.

==============================
ANIMATION PLAYER ACTIONS
==============================
These actions control the playback of keyframe animations via Animation Player components.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Start | Starts an animation on the target Animation Player. | Animation Player reference | Play animation on user interaction |
| Stop | Stops a running animation. | Animation Player reference | Cancel animation, reset to start |
| Pause | Pauses a running animation (can be resumed). | Animation Player reference | Temporarily freeze animation |
| Resume | Resumes a paused animation. | Animation Player reference | Continue after pause |

==============================
STATE MANAGER ACTIONS
==============================
These actions control State Manager state transitions.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Go to State | Sets a State Manager to a specific state. | TargetStateManager, TargetStateGroup, TargetState, Immediate | Switch UI states on user interaction |
| Next State | Advances to the next state in the state group. | TargetStateManager, TargetStateGroup | Cycle through states (e.g., tabs) |
| Previous State | Goes to the previous state in the state group. | TargetStateManager, TargetStateGroup | Navigate backward through states |

Tool call example — Go to State action:
```
manage_trigger(
  action="add_action",
  node_path="RootPage/MyButton",
  trigger_name="ClickTrigger",
  action_type="Kanzi.DispatchMessageAction",
  action_properties={
    "MessageType": "Message.StateManager.GoToState",
    "RoutingTarget": "RootPage/StateManagerNode"
  }
)
```

==============================
ACTIVITY HOST ACTIONS
==============================
These actions control Activity activation/deactivation.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Activate Activity | Activates a child Activity in the Activity Host. On success, Exclusive Activity Host deactivates the previously active Activity. | Target Activity | Navigate to a screen, show a panel |
| Deactivate Activity | Deactivates a child Activity. Only works in Parallel Activity Host. | Target Activity | Dismiss a parallel panel |

EXCLUSIVE ACTIVITY HOST ACTIONS

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Navigate To Next Activity | Navigates to the next Activity in an Exclusive Activity Host. | Activity Host reference | Swipe/arrow navigation through Activities |
| Navigate To Previous Activity | Navigates to the previous Activity in an Exclusive Activity Host. | Activity Host reference | Back navigation through Activities |

==============================
FOCUS ACTIONS
==============================
These actions control focus behavior.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Move Focus | Moves focus to the next focusable node in the specified direction. | FocusDirection | D-pad/keyboard navigation |
| Move Scope Focus Forward | Moves focus to the next focusable node in the forward direction within a focus scope. | Focus scope node reference | Tab forward within a group |
| Move Scope Focus Backward | Moves focus to the previous focusable node in the backward direction within a focus scope. | Focus scope node reference | Tab backward within a group |
| Try Set Focus | Sets focus to a specific node anywhere in the tree. | TargetItem (node reference) | Direct focus after overlay opens, state change |

==============================
SCROLL VIEW ACTIONS
==============================
These actions control scroll behavior on Scroll View and Grid List Box nodes.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Scroll Down | Scrolls one step down. | Target Scroll View / Grid List Box | Button-driven scrolling |
| Scroll Up | Scrolls one step up. | Target Scroll View / Grid List Box | Button-driven scrolling |
| Scroll Left | Scrolls one step left. | Target Scroll View / Grid List Box | Horizontal scroll control |
| Scroll Right | Scrolls one step right. | Target Scroll View / Grid List Box | Horizontal scroll control |
| Scroll Page Down | Scrolls one page (layout height) down. | Target Scroll View / Grid List Box | Page-by-page navigation |
| Scroll Page Up | Scrolls one page (layout height) up. | Target Scroll View / Grid List Box | Page-by-page navigation |
| Scroll Home | Scrolls to the beginning. | Target Scroll View / Grid List Box | Jump to top |
| Scroll End | Scrolls to the end. | Target Scroll View / Grid List Box | Jump to bottom |
| Set Scroll | Sets the scroll position to an absolute value. | Target Scroll View, scroll position values | Precise scroll positioning |
| Set Scroll Target | Sets the scroll target of a Scroll View node. | Target Scroll View, target node reference | Scroll to a specific child element |

==============================
LIST BOX ACTIONS
==============================
These actions control focus and navigation in List Box nodes.

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Move Focus | Moves key focus in a List Box to: Next/Previous item, First/Last item, Next/Previous page. | FocusMoveTarget | Arrow key navigation in lists |
| Try Set Focus To List Item | Sets key focus to the item at a specific index. | Item index | Programmatic list item selection |

==============================
TEXT BOX ACTIONS
==============================
These actions control text editing in Text Box nodes.

CURSOR AND SELECTION ACTIONS

| Display Name | Description | Typical Use |
|---|---|---|
| Move Cursor Forward | Moves cursor one character forward. | Keyboard text navigation |
| Move Cursor Backward | Moves cursor one character backward. | Keyboard text navigation |
| Move Cursor Home | Moves cursor before the first character. | Jump to start |
| Move Cursor To End | Moves cursor after the last character. | Jump to end |
| Move Cursor To Next Word | Moves cursor to the next word boundary. | Word-level navigation |
| Move Cursor To Previous Word | Moves cursor to the previous word boundary. | Word-level navigation |
| Select All | Selects all text in the Text Box. | Select all via keyboard |
| Select To End | Selects from cursor to end of text. | Shift+End equivalent |
| Select To Home | Selects from start to cursor position. | Shift+Home equivalent |
| Select Word At Cursor | Selects the word at the cursor. | Double-click word selection |
| Select Text | Selects text between Start Position and End Position. | Programmatic selection |
| Clear Selection | Clears the current text selection. | Deselect |
| Move Selection Start Forward/Backward | Moves selection start handle by one character. | Selection fine-tuning |
| Move Selection Start One Word Forward/Backward | Moves selection start handle by one word. | Word-level selection |
| Move Selection End Forward/Backward | Moves selection end handle by one character. | Selection fine-tuning |
| Move Selection End One Word Forward/Backward | Moves selection end handle by one word. | Word-level selection |

EDITING ACTIONS

| Display Name | Description | Typical Use |
|---|---|---|
| Enter Editing State | Makes a Text Box enter editing state. | Activate text input |
| Leave Editing State | Makes a Text Box leave editing state. | Deactivate text input |
| Insert Text At Cursor | Inserts text at the cursor position. | Paste-like behavior |
| Insert Text | Inserts text at a specified position. | Programmatic text insertion |
| Delete At Cursor | Deletes character to the right of cursor. | Delete key |
| Backspace At Cursor | Deletes character to the left of cursor. | Backspace key |
| Delete Word At Cursor | Deletes characters to the next word boundary (forward). | Ctrl+Delete equivalent |
| Backspace Word At Cursor | Deletes characters to the previous word boundary (backward). | Ctrl+Backspace equivalent |
| Delete Selection | Deletes selected text. | Delete selected content |
| Delete Text | Deletes text between Start Position and End Position. | Programmatic deletion |
| Commit Composition Text | Commits IME composition text. | IME confirm |
| Cancel Text Composition | Discards IME composition text. | IME cancel |

==============================
VALUE ACCUMULATOR ACTIONS
==============================
These actions control Value Accumulator playback.

| Display Name | Description | Typical Use |
|---|---|---|
| Start | Starts the Value Accumulator animation on its target property. | Begin value accumulation |
| Stop | Stops and resets the Value Accumulator to initial value. | Cancel accumulation |
| Pause | Pauses the Value Accumulator animation. | Temporarily freeze |
| Resume | Resumes a paused Value Accumulator animation. | Continue accumulation |

==============================
PREFAB VIEW ACTIONS
==============================

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Start Asynchronous Load | Starts asynchronous loading of resources from a specified prefab. | Target prefab reference | Lazy-load heavy content on demand |

==============================
THEME ACTIONS
==============================

| Display Name | Description | Key Properties | Typical Use |
|---|---|---|---|
| Activate Theme | Activates a specified theme. | Target theme reference | Day/night mode switch, branding change |

==============================
PAGE ACTIONS (DEPRECATED)
==============================
NOTE: Page and Page Host nodes are deprecated. Use Activity and Activity Host nodes instead.

| Display Name | Description |
|---|---|
| Navigate to Page | Navigates to a specified Page node. |
| Navigate to Parent | Navigates to the parent Page Host of a Page node. |
| Navigate to Next | Navigates to the next Page in a Page Host. |
| Navigate to Previous | Navigates to the previous Page in a Page Host. |

==============================
COMMON MISTAKES

  - Using Kanzi.ApplyPropertyAction or Kanzi.ApplyActivationAction outside a DataTrigger — these
    actions ONLY work inside Data Triggers. Use Kanzi.SetPropertyAction in regular triggers instead.

  - Creating a SetPropertyAction without setting TargetItem — the action has no target node and
    does nothing. Always set TargetItem to the node path that owns the property to change.

  - Creating a SetPropertyAction without setting PropertyType — the action does not know which
    property to change. Always specify the property type (e.g., "Node.Visible", "Node.Width").

  - Creating a SetPropertyAction without setting PropertyValue — the action has no value to apply.
    Also set ValueFrom to "Fixed" for literal values.

  - Using DispatchMessageAction without MessageType — the action has no message to send. Always
    specify the message type (e.g., "Message.StateManager.GoToState").

  - Using DispatchMessageAction without RoutingTarget — the message has no destination. Always
    specify the target node path.

  - Using Animation Player actions without a target Animation Player — the action does not know
    which animation to control. Ensure the target node has an Animation Player component and
    reference it in the action.

  - Using Set Property to toggle a boolean when Toggle Button would be simpler — prefer
    `Toggle Button 2D` with a binding to `Button.IsPressed` for boolean toggle scenarios.

  - Trying to play animations directly instead of using Animation Player — Kanzi uses the
    Animation Player component pattern. Add an Animation Player to the node first, then use
    Start/Stop/Pause/Resume actions to control it.

  - Using Page actions in new code — Page and Page Host nodes are deprecated. Use Activity and
    Activity Host actions (Activate Activity, Navigate To Next Activity) instead.

RELATED ENTRIES
  query_knowledge: Reference — trigger types catalog
  query_knowledge: Recipe — button-driven interactions
