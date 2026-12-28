---
title: Recipe — timeline sequence authoring
description: How to compose timeline entries, control playback, nest timelines, and combine animations.
tags: [recipe, timeline, sequence, animation, playback, composition]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

Timeline Sequence Authoring

WHEN TO USE
The user wants to orchestrate multiple animations in sequence — play animation A then animation B, or play several animations in parallel with specific timing. Use this when the request involves "play after", "sequence", "chain animations", "stagger", or "combine animations".

TIMELINE SEQUENCE STRUCTURE

```
Timeline Sequence (scheduler)
  ├── Timeline Entry 1 → Animation Clip A (start=0, duration=500ms)
  ├── Timeline Entry 2 → Animation Clip B (start=300, duration=400ms)  // overlaps with A
  └── Timeline Entry 3 → Animation Clip C (start=900, duration=200ms)
```

A Timeline Sequence contains one or more Timeline Entries. Each entry references an Animation Clip and controls when and how it plays. Entries can overlap for blended transitions.

STEPS

### Step 1: Create Animation Clips for Each Animation

```
create_resource(resource_name="SlideInClip", resource_category="Animation Clips", resource_type="Animation Clip")
create_resource(resource_name="FadeInClip", resource_category="Animation Clips", resource_type="Animation Clip")
```

### Step 2: Create Animation Data under Each Clip

```
create_resource(resource_name="SlideAnim", resource_category="Animation Data", resource_type="Animation Data", parent_resource_name="SlideInClip")
set_property(target_kind="resource", resource_name="SlideAnim", resource_type="animation_data", property_name="AnimationTargetPropertyName", value="RenderTransformation")
set_property(target_kind="resource", resource_name="SlideAnim", resource_type="animation_data", property_name="AnimationTargetPropertyAttribute", value="TRANSLATION_X")

create_resource(resource_name="FadeAnim", resource_category="Animation Data", resource_type="Animation Data", parent_resource_name="FadeInClip")
set_property(target_kind="resource", resource_name="FadeAnim", resource_type="animation_data", property_name="AnimationTargetPropertyName", value="Node.Opacity")
```

### Step 3: Create the Timeline Sequence

```
create_resource(resource_name="EntranceSequence", resource_category="Timeline Sequences", resource_type="Timeline Sequence")
```

### Step 4: Add Timeline Entries with Staggered Timing

```
// Entry 1: Slide starts at t=0
create_resource(resource_name="SlideEntry", resource_category="Timeline Entries", resource_type="Timeline Entry", parent_resource_name="EntranceSequence")
set_property(target_kind="resource", resource_name="SlideEntry", resource_type="timeline_entry", property_name="TimelineEntryStartTime", value=0)
set_property(target_kind="resource", resource_name="SlideEntry", resource_type="timeline_entry", property_name="TimelineEntryTargetReference", value="SlideInClip")
set_property(target_kind="resource", resource_name="SlideEntry", resource_type="timeline_entry", property_name="TimelineEntryPlaybackMode", value="NORMAL")

// Entry 2: Fade starts at t=300ms (overlapping with slide)
create_resource(resource_name="FadeEntry", resource_category="Timeline Entries", resource_type="Timeline Entry", parent_resource_name="EntranceSequence")
set_property(target_kind="resource", resource_name="FadeEntry", resource_type="timeline_entry", property_name="TimelineEntryStartTime", value=300)
set_property(target_kind="resource", resource_name="FadeEntry", resource_type="timeline_entry", property_name="TimelineEntryTargetReference", value="FadeInClip")
set_property(target_kind="resource", resource_name="FadeEntry", resource_type="timeline_entry", property_name="TimelineEntryPlaybackMode", value="NORMAL")
```

### Step 5: Bind to Animation Player

```
add_property(target_kind="node", node_path="RootPage/MyPanel", property_type="AnimationPlayer")
set_property(target_kind="node", node_path="RootPage/MyPanel", property_name="AnimationPlayer.Timeline", value="EntranceSequence")
```

NESTED TIMELINES
To create hierarchical animation compositions, use Animation Child Clips inside an Animation Clip:

```
create_resource(resource_name="ChildClip1", resource_type="Animation Child Clip", parent_resource_name="ParentClip")
```

Animation Child Clips allow grouping sub-animations within a parent clip, enabling reusable animation blocks.

BLENDING ANIMATIONS
To blend overlapping animations, set the Entry Weight on each Timeline Entry:
```
set_property(target_kind="resource", resource_name="SlideEntry", resource_type="timeline_entry", property_name="EntryWeight", value=0.7)
set_property(target_kind="resource", resource_name="FadeEntry", resource_type="timeline_entry", property_name="EntryWeight", value=0.3)
```

PLAYBACK MODES PER ENTRY
| Mode | Behavior |
|---|---|
| NORMAL | Plays forward from start to end |
| REVERSE | Plays backward from end to start |
| PING_PONG | Forward then backward |

LOOPING
Set `TimelineEntryRepeatCount`:
- `0` — infinite loop
- `N` — play N times

TRIGGERING PLAYBACK
To trigger animation playback from user interaction (button click, etc.), use a Message Trigger + Play Animation Action:
```
create_trigger(node_path="RootPage/PlayButton", trigger_type="MessageTrigger")
manage_trigger_action(node_path="RootPage/PlayButton", action_type="PlayAnimationAction", ...)
```

COMMON MISTAKES
1. **Entries not referenced**: Every Timeline Entry must have `TimelineEntryTargetReference` pointing to an existing Animation Clip name.
2. **Overlapping clips without weights**: If two entries overlap and you want a blend, set Entry Weight on both — otherwise the last one wins.
3. **Wrong parent_resource_name**: Timeline Entries MUST specify `parent_resource_name="SequenceName"` to be part of the correct sequence.
4. **Missing Animation Player**: The target node needs an Animation Player component bound to the sequence.
5. **Time unit confusion**: All times are in **milliseconds**, not seconds.

query_knowledge: animation-clip-workflow
query_knowledge: button-interaction-patterns
