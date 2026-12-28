---
title: Recipe — UI control patterns
description: Standard patterns for creating buttons, toggles, sliders, scroll views, and grid list boxes with data binding and interaction feedback.
tags: [recipe, ui, button, toggle, slider, scroll-view, grid-list, controls, binding]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

UI Control Patterns

WHEN TO USE
The user wants to create interactive UI controls — buttons that do things, toggles that switch state, sliders that adjust values, scrollable lists. Use this when the request mentions "button", "toggle", "slider", "scroll", "list", or "control".

PATTERN 1 — BUTTON 2D / BUTTON 3D

Button nodes emit built-in messages (Button.Click, Button.Pressed, Button.Released) that Message Triggers listen for.

```
// Create button
create_node(node_type="Button 2D", node_name="SubmitBtn", parent_path="RootPage")

// Set appearance
set_property(target_kind="node", node_path="RootPage/SubmitBtn", property_name="Node2D.Width", value=200)
set_property(target_kind="node", node_path="RootPage/SubmitBtn", property_name="Node2D.Height", value=60)

// Add click trigger
create_trigger(node_path="RootPage/SubmitBtn", trigger_type="MessageTrigger")
// Then add action via manage_trigger_action
```

Button states: Default, Pressed, Disabled. Configure appearance per state using State Manager.

PATTERN 2 — TOGGLE BUTTON 2D

Toggle buttons switch between On/Off states.

```
create_node(node_type="Toggle Button 2D", node_name="DarkModeToggle", parent_path="RootPage")

// Read toggle state
get_property(target_kind="node", node_path="RootPage/DarkModeToggle", property_name="ToggleButtonConcept.IsOn")

// Bind to toggle state
create_binding(target_kind="node", node_path="RootPage/Overlay", property_name="Node.Opacity",
    property_field="WHOLE_PROPERTY", expression="bool({@../DarkModeToggle/ToggleButtonConcept.IsOn}) ? 0.8 : 0.0")
```

PATTERN 3 — SLIDER 2D

Slider controls a numeric value within a range.

```
create_node(node_type="Slider 2D", node_name="VolumeSlider", parent_path="RootPage")

// Configure range
set_property(target_kind="node", node_path="RootPage/VolumeSlider", property_name="SliderConcept.MinimumValue", value=0)
set_property(target_kind="node", node_path="RootPage/VolumeSlider", property_name="SliderConcept.MaximumValue", value=100)
set_property(target_kind="node", node_path="RootPage/VolumeSlider", property_name="SliderConcept.Value", value=50)
```

Bind slider value to other properties:
```
create_binding(target_kind="node", node_path="RootPage/MyNode", property_name="Node.Opacity",
    property_field="WHOLE_PROPERTY",
    expression="float({@../VolumeSlider/SliderConcept.Value}) / 100.0")
```

PATTERN 4 — SCROLL VIEW 2D

Scroll View enables panning through content larger than the viewport.

```
create_node(node_type="Scroll View 2D", node_name="ContentScroll", parent_path="RootPage")

// Add content inside the scroll view
create_node(node_type="Empty Node 2D", node_name="LongContent", parent_path="RootPage/ContentScroll")
set_property(target_kind="node", node_path="RootPage/ContentScroll/LongContent", property_name="Node2D.Height", value=2000)
```

Add the ScrollView2D component if the node type doesn't include it by default:
```
add_property(target_kind="node", node_path="RootPage/MyList", property_type="ScrollView2D")
```

PATTERN 5 — GRID LIST BOX 2D

Grid List Box displays items in a grid with data binding.

```
create_node(node_type="Grid List Box 2D", node_name="ItemGrid", parent_path="RootPage")
set_property(target_kind="node", node_path="RootPage/ItemGrid", property_name="GridLayout2D.Columns", value=3)
```

INTERACTION FEEDBACK
For visual feedback on hover/press:

```
// Create trigger for button press
create_trigger(node_path="RootPage/SubmitBtn", trigger_type="MessageTrigger")

// Add action to change property on press
manage_trigger_action(
    node_path="RootPage/SubmitBtn",
    trigger_type="MessageTrigger",
    action_type="SetPropertyAction",
    target_path="RootPage/SubmitBtn",
    property_name="Node2D.Visual.DefaultBrush",
    value="pressed_brush")
```

DATA BINDING TO CONTROLS
Bind control values to application properties:

```
// Create a custom property for data
create_resource(resource_name="Volume", resource_type="property_type")

// Bind slider to the property
create_binding(target_kind="node", node_path="RootPage/VolumeSlider",
    property_name="SliderConcept.Value", property_field="WHOLE_PROPERTY",
    expression="{DataContext.Volume}")
```

COMMON MISTAKES
1. **Using Empty Node instead of Button**: Empty Nodes don't emit click messages. Always use Button 2D/3D for click interactions.
2. **Missing trigger for interaction**: Creating a button without a Message Trigger means nothing happens on click. Always pair Button + MessageTrigger + Action.
3. **Slider range not set**: Without MinimumValue/MaximumValue, the slider may not behave as expected.
4. **Scroll View content size**: Content inside a Scroll View must be larger than the viewport to enable scrolling.
5. **Wrong property names for toggle**: Use `ToggleButtonConcept.IsOn`, not `IsChecked` or `IsToggled`.

query_knowledge: button-interaction-patterns
query_knowledge: layout-strategies
query_knowledge: trigger-types-reference
query_knowledge: trigger-action-types-reference
