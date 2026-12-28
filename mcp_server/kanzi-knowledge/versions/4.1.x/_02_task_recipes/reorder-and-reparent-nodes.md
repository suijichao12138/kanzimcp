---
title: Recipe — reorder and reparent nodes and resources
description: Move a node or resource to a new parent, or reorder it among its siblings (top, bottom, a specific index, or before/after a named sibling), including render passes inside a render pass prefab.
tags: [recipe, node, resource, render-pass, prefab, uniform, material-type, workflow]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Reorder and Reparent Nodes and Resources

PURPOSE
Two common structural edits: changing an item's parent (inheritance) and changing its order among siblings. Both apply to the scene graph (via move_node) and to hierarchical resources such as render passes and states (via move_resource). Moving an item always carries its whole subtree with it.

REPARENT A NODE (change its parent)
Provide target_parent_path. The node and all its children move under the new parent.

  move_node(node_path="Scene/light_car", target_parent_path="Scene/lights_root")

The move is rejected if the target parent is inside the subtree being moved (you cannot move a node under one of its own descendants).

REORDER A NODE AMONG ITS SIBLINGS
Use the placement argument. Omit target_parent_path to reorder within the current parent; include it to reparent and position in one call.

  placement="first"                       — move to the top of the parent's child list
  placement="last"                        — move to the bottom
  placement="up"   (position=steps)       — move up by N steps (default 1); use for "move one position up"
  placement="down" (position=steps)       — move down by N steps (default 1)
  placement="index" with position=2       — move to a specific zero-based rank (third slot)
  placement="before", relative_to=<name>  — move directly ahead of a named sibling
  placement="after",  relative_to=<name>  — move directly behind a named sibling

For a relative "one position up/down" move, use placement "up"/"down" — do NOT use a negative index. Negative index values count from the end (-1 = last), which is not the same as moving up. Moving an item to the position it already occupies is a no-op and is skipped.

Examples:

  move_node(node_path="Scene/camera_scene", placement="before", relative_to="camera_shadow")
  move_node(node_path="Root/Panel/Button", placement="first")
  move_node(node_path="Root/Panel/Button", placement="up")

The relative_to argument names the sibling to anchor against; give its name (or a full path — the final segment is matched). It is required for before/after and must resolve to a sibling under the resolved parent.

REORDER OR REPARENT A RESOURCE
move_resource takes the same placement, relative_to, and position arguments. Omit target_parent_resource_name to reorder within the current parent — this is how you reorder render passes inside a render pass prefab, where execution order is the child order.

  move_resource(resource_name="ShadowPass", resource_type="render pass", placement="after", relative_to="ClearPass")
  move_resource(resource_name="Pressed", resource_type="state", target_parent_resource_name="ButtonStates")

WHEN NEITHER MOVES
If you supply neither a target parent nor a placement/position, the call is a no-op and returns a validation error asking you to specify one. Always give at least one.

RELATED — SYNC MATERIAL UNIFORMS
Not an ordering task, but the same "keep the project consistent" family. When a material type's shader uniforms change (for example after toggling a preprocessor macro that exposes a uniform, or hand-editing shader source), the material's properties can drift out of sync and cause shader-compile errors. sync_material_uniforms rebuilds the property set to match the current uniforms — the explicit equivalent of the Studio "Sync with Uniforms" command.

  sync_material_uniforms(material_type_name="SmartVertexPhong")

modify_shader and set_preprocessor_definition already sync automatically, so reach for sync_material_uniforms only when uniforms changed by some other path or a material type's properties look stale.
