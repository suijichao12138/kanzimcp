---
title: Recipe — animation clip creation and property binding
description: Step-by-step guide for creating keyframe animations, configuring Animation Data, and binding animations to node properties.
tags: [recipe, animation, clip, keyframe, timeline, property-binding]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

Animation Clip Creation and Property Binding

WHEN TO USE
The user wants to animate a property over time — fade in/out, move, rotate, scale, change color, etc. Use this workflow whenever the request involves "animate", "fade", "transition", "move smoothly", or "play an animation".

ANIMATION RESOURCE HIERARCHY
Kanzi animations are structured as a hierarchy of resources:

```
Animation Clip (container)
  └── Animation Data (targets one property)
       └── Keyframes (set in Kanzi Studio Timeline editor)
Timeline Sequence (playback scheduler)
  └── Timeline Entry (references an Animation Clip)
```

- **Animation Clip** — Top-level container that groups Animation Data items.
- **Animation Data** — Targets a specific property on a specific node type.
- **Timeline Sequence** — Orchestrates playback of one or more Timeline Entries.
- **Timeline Entry** — References an Animation Clip and controls playback timing.

STEPS

### Step 1: Create the Animation Clip

```
create_resource(
    resource_name="FadeInClip",
    resource_category="Animation Clips",
    resource_type="Animation Clip"
)
```

Set clip timing properties:
```
set_property(target_kind="resource", resource_name="FadeInClip", resource_type="animation_clip",
    property_name="AnimationClipStartTime", value=0)
set_property(target_kind="resource", resource_name="FadeInClip", resource_type="animation_clip",
    property_name="AnimationClipEndTime", value=1000)  // 1 second in milliseconds
```

### Step 2: Create Animation Data under the Clip

```
create_resource(
    resource_name="OpacityAnim",
    resource_category="Animation Data",
    resource_type="Animation Data",
    parent_resource_name="FadeInClip"
)
```

Configure the target property:
```
set_property(target_kind="resource", resource_name="OpacityAnim", resource_type="animation_data",
    property_name="AnimationTargetPropertyName", value="Node.Opacity")
set_property(target_kind="resource", resource_name="OpacityAnim", resource_type="animation_data",
    property_name="AnimationTargetPropertyAttribute", value="WHOLE_PROPERTY")
```

Common `AnimationTargetPropertyAttribute` values:
- `WHOLE_PROPERTY` — for scalar properties (Opacity, Width, etc.)
- `TRANSLATION_X`, `TRANSLATION_Y`, `TRANSLATION_Z` — for RenderTransformation components
- `SCALE_X`, `SCALE_Y`, `SCALE_Z` — for scale components
- `ROTATION_X`, `ROTATION_Y`, `ROTATION_Z` — for rotation components
- `COLOR_R`, `COLOR_G`, `COLOR_B`, `COLOR_A` — for color components

### Step 3: Create the Timeline Sequence

```
create_resource(
    resource_name="FadeInSequence",
    resource_category="Timeline Sequences",
    resource_type="Timeline Sequence"
)
```

### Step 4: Create a Timeline Entry under the Sequence

```
create_resource(
    resource_name="FadeInEntry",
    resource_category="Timeline Entries",
    resource_type="Timeline Entry",
    parent_resource_name="FadeInSequence"
)
```

Configure the entry:
```
set_property(target_kind="resource", resource_name="FadeInEntry", resource_type="timeline_entry",
    property_name="TimelineEntryStartTime", value=0)
set_property(target_kind="resource", resource_name="FadeInEntry", resource_type="timeline_entry",
    property_name="TimelineEntryPlaybackMode", value="NORMAL")  // NORMAL, REVERSE, PING_PONG
set_property(target_kind="resource", resource_name="FadeInEntry", resource_type="timeline_entry",
    property_name="TimelineEntryRepeatCount", value=1)
set_property(target_kind="resource", resource_name="FadeInEntry", resource_type="timeline_entry",
    property_name="TimelineEntryTargetReference", value="FadeInClip")
```

### Step 5: Add Animation Player Component to the Target Node

```
add_property(
    target_kind="node",
    node_path="RootPage/MyNode",
    property_type="AnimationPlayer"
)
```

### Step 6: Bind the Animation Player to the Timeline Sequence

```
set_property(target_kind="node", node_path="RootPage/MyNode",
    property_name="AnimationPlayer.Timeline", value="FadeInSequence")
```

KEYFRAME LIMITATION
You can create and configure the full animation resource hierarchy using tools. However, **you cannot add individual keyframes programmatically** — keyframes must be added in the Kanzi Studio Timeline editor. When the user requests keyframe animations, set up the complete hierarchy and instruct the user to add keyframes in the editor.

COMMON ANIMATION TARGETS
| User Request | AnimationTargetPropertyName | AnimationTargetPropertyAttribute |
|---|---|---|
| Fade in/out | Node.Opacity | WHOLE_PROPERTY |
| Move X/Y/Z | RenderTransformation | TRANSLATION_X/Y/Z |
| Scale | RenderTransformation | SCALE_X/Y/Z |
| Rotate | RenderTransformation | ROTATION_X/Y/Z |
| Color change | Brush.Color (on material) | COLOR_R/G/B/A |
| Layout width | Node2D.Width | WHOLE_PROPERTY |

PLAYBACK MODES
- `NORMAL` — plays forward once
- `REVERSE` — plays backward once
- `PING_PONG` — plays forward then backward

To loop: set `TimelineEntryRepeatCount` to 0 (infinite) or a specific count.

COMMON MISTAKES
1. **Missing parent_resource_name**: Animation Data must specify `parent_resource_name="ClipName"` to be nested under the correct Animation Clip. Without it, the data item is orphaned.
2. **Wrong property name**: Use Kanzi-style property names like `Node.Opacity`, not `Opacity` or `Node2D.Opacity`. Call list_properties on the target node to verify.
3. **Missing Animation Player**: The node needs an Animation Player component and its Timeline property set to the Timeline Sequence — otherwise nothing plays.
4. **Forgetting the Timeline Entry Target**: The Timeline Entry's `TimelineEntryTargetReference` must match the Animation Clip's resource name exactly.
5. **Resource type mismatch**: Use `resource_type="animation_clip"`, `resource_type="animation_data"`, etc. — not the category name.

query_knowledge: timeline-sequence-authoring
query_knowledge: button-interaction-patterns
