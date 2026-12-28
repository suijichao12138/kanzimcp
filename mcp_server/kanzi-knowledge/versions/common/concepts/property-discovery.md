---
title: Property discovery workflow
description: Order of operations for listing, adding, reading, setting, and removing node / prefab / resource properties.
tags: [property, discovery, list, add, get, set, remove, readback, workflow]
source: [plugin, docs]
kanzi_version: 4.1.0-alpha2
---
Property Discovery

PURPOSE
When you do not know which properties exist on a node or resource, use this discovery workflow before guessing names. It covers the three property surfaces — nodes, prefabs, and resources — and explains the readback quirks that catch out both humans and LLMs.

UNIFIED PROPERTY TOOLS
Use the same five tools across every target kind — pass `target_kind` to pick which:

  list_properties(target_kind, ...)   — properties currently set on the target
                                         frequently_added_only=true returns the curated short list
                                         (node / resource / prefab only)
  add_property(target_kind, ...)       — attach a property so it becomes readable / writable
                                         (node / resource / prefab only)
  get_property(target_kind, ...)       — read the current value
  set_property(target_kind, ..., value=...) — write a value (requires the property to already exist;
                                         if missing it returns an error directing you to add_property)
  remove_property(target_kind, ...)    — detach the property, revert to the target's default
                                         (node / resource / prefab only)

  target_kind values: 'node' | 'resource' | 'prefab' | 'node_component' | 'trigger_action'
  Identifier args per kind:
    node:           node_path
    resource:       resource_name + resource_type (optional parent_resource_name for hierarchical)
    prefab:         prefab_name
    node_component: node_path + component_name (optional prefab_name for prefab template)
    trigger_action: node_path + trigger_index + action_index (optional prefab_name)

The legacy per-kind variants (`list_properties`, `set_property`, `add_property`, ...) still work and are still accepted by the executor, but are deprecated — their descriptions are prefixed with "DEPRECATED" in the tool catalog. Prefer the unified tools in new code.

GENERAL PATTERN
  1. Discover what exists           (`list_properties` with target args).
  2. Discover what can be added     (same call with `frequently_added_only=true`).
  3. Add the property               (`add_property`) if you need it for readback.
  4. Get / set                       (`get_property` / `set_property`).
  5. Remove                          (`remove_property`) to revert.

WRITE PRECHECK BEHAVIOUR
`set_property(target_kind=...)` checks that the property already exists on the target (it is
inherent, or was previously added) before writing. It does NOT auto-add a missing property.
- If the property is an *addable* Property Type that has not been added yet, set_property returns
  a non-retryable error naming the canonical Property Type and telling you to call
  `add_property(target_kind=..., property_name='<canonical name>')` first, then set_property.
- If the property name does not resolve to anything (typo, wrong type prefix, target has no such
  property), set_property returns a non-retryable error pointing you at `list_properties`.
`get_property(target_kind=...)` on a property that was never set and never added may return null
— if you need a clean read, add the property first with `add_property(target_kind=..., ...)`.

READBACK QUIRKS
  Node3D.LayoutTransformation   may return null from `get_property` even when a transform is in effect.
                                Treat the Preview as the source of truth.
  Properties auto-added by 3D import  may not appear in `list_properties(..., frequently_added_only=true)`.
                                If a property you expect is missing from the "available to add" list, the
                                `set_property` write-precheck will tell you whether to call `add_property`
                                first; it will not silently add the property for you.

MATERIAL TYPE vs MATERIAL INSTANCE
Material resources come in two shapes and are addressed by different names in different calls:
  Material type     SmartPhong, SmartPhysicallyBased, Textured, Unlit, ...
                    Used as an argument to `create_material` and as the `MaterialType` property of a material instance.
  Material instance has a `Material` suffix (e.g. SmartPhongMaterial)
                    The thing you set colours and textures on with `set_property(target_kind='resource', resource_type='material', ...)`.

When in doubt, `create_resource` takes the type name, and `get_property` / `set_property` with target_kind='resource' take the instance name.

NAMING CONVENTIONS
Property names are case-sensitive and include the type prefix (`Node.Name`, not `Name`; `Node2D.Width`, not `Width`). If a call fails with "property not found", spelling and the prefix are the first things to check.

NODE COMPONENT AND TRIGGER ACTION PROPERTIES
Some properties are not directly on the node — they live on a node component (e.g.,
Button2D, VideoPlayer, Viewport2D attached to a node) or on a trigger action (e.g., a
state machine transition action, a set-property action). To read or write these, use
`get_property` / `set_property` with `target_kind='node_component'` or
`target_kind='trigger_action'`:

  // Read a property on a node component
  list_properties(target_kind="node_component", node_path="RootPage/Button",
      component_name="Button2D")
  get_property(target_kind="node_component", node_path="RootPage/Button",
      component_name="Button2D", property_name="Button2D.TriggerOnClick")
  set_property(target_kind="node_component", node_path="RootPage/Button",
      component_name="Button2D", property_name="Button2D.TriggerOnClick", value=true)

  // Read a property on a trigger action inside a node (trigger_index + action_index)
  get_property(target_kind="trigger_action", node_path="RootPage/Button",
      trigger_index=0, action_index=0, property_name="StateMachine.State")
  set_property(target_kind="trigger_action", node_path="RootPage/Button",
      trigger_index=0, action_index=0,
      property_name="StateMachine.State", value="Open")

Always call `list_properties` on the node component or trigger action first to discover
available property names before attempting to read or write them.
