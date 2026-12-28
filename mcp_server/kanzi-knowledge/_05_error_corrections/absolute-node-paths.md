---
title: Error — using relative paths where absolute are required
description: Node-path arguments to most tools are absolute project paths. Relative paths ('./', '../') belong in binding expressions, not tool arguments.
tags: [error, node-path, path, absolute, relative, binding, tool-argument]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Node Paths in Tool Arguments Are Absolute

SYMPTOM
A tool call fails with "node not found" or targets the wrong node because the `node_path` argument was written in a relative form:

  set_property(target_kind='node', node_path = "./Button",
                    property_name = "Node.Visible",
                    value     = false)
  → fails or targets the wrong thing.

Or the assistant writes paths relative to the currently selected node in Studio, assuming the tool resolves them:

  set_property(target_kind='node', node_path = "../Gauge",
                    ...)
  → fails.

CORRECTION
Node-path arguments to tools like `set_property`, `get_property`, `create_node`, `create_binding`, `manage_trigger`, etc., are **absolute paths from the project root** (typically starting with `Screens/...` or `RootPage/...` or the project's top-level container name).

  set_property(target_kind='node', node_path = "Screens/DefaultScreen/Content/Button",
                    property_name = "Node.Visible",
                    value     = false)

To discover the absolute path of something:
  - `search_entities` returns the currently selected node's full path — a reliable anchor for the user's intent.
  - `list_properties(target_kind='node')` without a path argument may not work; be ready to give it the absolute path.
  - If the user says "the button I have selected", call `search_entities` to turn that into a real path.

RELATIVE PATHS ARE FOR BINDING EXPRESSIONS
The `./`, `../`, and `@alias` forms are valid **inside binding expressions** (the `expression` argument to `create_binding`), where they are resolved relative to the target node of the binding at evaluation time:

  create_binding(target_path = "Screens/.../Needle",
                 target_kind = "node",
                 property_name    = "Node2D.RenderTransformation",
                 property_field   = "WHOLE_PROPERTY",
                 expression       = "{ ../../Vehicle.Speed * 1.385 }",
                 binding_mode     = "ONE_WAY")

Here `../../Vehicle.Speed` is relative to the target node of the binding (the Needle). That is correct. But the `target_path` above **is** absolute.

DISCOVERY HELPERS
  get_selected_item                         — absolute path of the current Studio selection.
  get_relative_path(from, to)               — computes the relative path between two absolute paths (useful for authoring binding expressions, not for tool arguments).

PATH SYNTAX REMINDERS
  - Paths use forward slash `/` as separator.
  - Paths are case-sensitive.
  - A path fragment matches a node's name (the `Node.Name` property), so "Button" not "Button 2D" (the latter is the node type, not its name).
  - Spaces are allowed in names, and therefore in paths: "Screens/Default Screen/My Button" is valid.

SECOND-ORDER ERROR
If a path passes once and then fails after the user renames a node, the rename changed `Node.Name` on the node, invalidating every path that traversed through it. Re-discover via `search_entities` or by asking the user rather than fabricating a new path from the old one.
