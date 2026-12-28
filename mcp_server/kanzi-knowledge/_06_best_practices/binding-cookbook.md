---
title: Binding cookbook
description: Validated binding chains for common HMI intents — door open/close, trunk, paint colour, lights (headlights / taillights turning on and off, often via a state manager), weather, wheel spin.
tags: [binding, cookbook, door, trunk, paint, lights, headlights, state-manager, turn-on-off, weather, wheel, hmi, chain]
source: [docs, plugin]
kanzi_version: 4.1.0-alpha2
---
Binding Cookbook

PURPOSE
When a user asks for a typical HMI behaviour, the data flow from "thing that changes" to "thing that looks different" is usually one of a handful of reusable chains. This cookbook documents those chains plus the debugging question to reach for first when a chain is built but not working.

CHAIN FORMAT
Each entry lists:
  INTENT — what the user asked for
  CHAIN  — the data flow from input to visible effect
  FIRST DIAGNOSTIC — the first question to ask when the chain is wired but the effect isn't visible

DOOR OPEN / CLOSE
  INTENT  Press a button, door rotates open.
  CHAIN   Button → Message Trigger → SetProperty Action → bool property (e.g. FL_Door_Open)
          → State Manager on the door node → Node3D.LayoutTransformation rotation
  FIRST DIAGNOSTIC
          Does the bool property change when you click? If yes, the trigger side is fine — check the state manager transitions and the rotation values in the Open/Closed states. If no, check the trigger action's TargetItem / PropertyType / BypassValue via `manage_trigger`.

TRUNK / HOOD OPEN / CLOSE
  INTENT  Same as door, different panel.
  CHAIN   Same structure. Typical property: Environment.OpenCloseTrunk or TrunkLid_Open.
  FIRST DIAGNOSTIC Same — the bool property change is the watershed.

CAR PAINT COLOUR
  INTENT  Press a button, car body paint changes colour.
  CHAIN   Button → Message Trigger → SetProperty Action → int property (e.g. CarColor enumerating paint variants)
          → State Manager on the paint material resource or on the model root
          → Material property change (BaseColorFactor or Diffuse), or material swap via MaterialType
  FIRST DIAGNOSTIC
          Does the int property change when you click? If yes and the colour still doesn't switch, the issue is almost always a mismatch between paint families (day vs night, normal vs rain, different material type) — the state manager is addressing one family, but the actually-rendered material is in another. Confirm the material instance names by asking the user or having them select each candidate material in Studio and calling `search_entities`.

LIGHTS ON / OFF
  INTENT  Press a button, headlights or taillights glow.
  CHAIN   Button → Message Trigger → SetProperty Action → bool property (e.g. IsLightOn)
          → State Manager on the lamp material(s) → Emissive colour and/or BlendIntensity
  FIRST DIAGNOSTIC
          Is BlendIntensity or Emissive actually changing? If yes but the visual is weak, the lamp has two material families (lens + emissive) and you're only driving one. Drive both.

WEATHER / AMBIENT SWITCH
  INTENT  Change global environment state — day/night, clear/rain.
  CHAIN   Button or external controller → int property (e.g. WeatherStatus)
          → State Manager that drives multiple targets: background image/HDRI, glass rain material, particle emitters, global ambient colour
  FIRST DIAGNOSTIC
          Does the int property change? If yes and only some aspects of the scene react, the state manager is missing one or more of its target property actions — e.g. it swaps the background but not the glass material. Add the missing state action.

WHEEL SPIN
  INTENT  Wheels rotate in response to speed or time.
  CHAIN   Speed property (float) or a timer → Animation Clip or binding → Node3D.LayoutTransformation rotation around axle axis on each wheel node
  FIRST DIAGNOSTIC
          Are the wheel meshes independent nodes? If they were fused into the body mesh by the DCC export, no transform will rotate them separately. Stop and ask the user to check / re-export with the wheels as their own nodes.

GAUGE NEEDLE (SPEED, RPM, FUEL, TEMPERATURE)
  INTENT  Gauge needle rotates to show a value.
  CHAIN   float property (e.g. VehicleSpeed in 0..260)
          → PropertyBinding or ExpressionBinding that maps range to rotation
          → Node3D.LayoutTransformation or Node2D.RenderTransformation on the needle
  FIRST DIAGNOSTIC
          Write the expression as `{ ../../Vehicle.Speed * 1.3846 }` (for 0..260 mapping to 0..360 degrees). If the needle doesn't move: check the source path resolves via `list_properties(target_kind='node')` on the source owner; check the target property is actually the rotation property, not the whole transform.

GENERAL DEBUGGING PRINCIPLE
For any "the chain is built but the effect isn't happening", trace the chain in the direction of data flow and identify the first link that isn't changing. That's where the real problem is. Don't re-wire downstream links before confirming data reaches them.
