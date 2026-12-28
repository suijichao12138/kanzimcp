---
title: Composite tasks — use plural property tools
description: When changing N properties on one target, prefer set_properties / remove_properties (one call) over repeated singletons (N calls + N LLM round trips). Node creation has no batch variant — loop create_node per child.
tags: [batch, composite, performance, workflow, best-practice]
source: [plugin]
kanzi_version: 4.1.0
ignore_refs: [applied, failed, "errors[]"]
---
Composite Task — Use Plural Property Tools

PURPOSE
Every singleton tool call costs one LLM round trip (think + format args + send). When you're making N changes to the same target, N singletons is N round trips for what could be one. Use the plural property tools.

WHEN TO REACH FOR EACH

`set_properties` — N property writes on one node / resource / prefab.
  When: "set Width=200, Height=50, Opacity=0.8 on /Screens/Main/Dashboard" → one call instead of three `set_property` calls.
  Args: `target_kind` ∈ {node, resource, prefab} plus the kind-specific identifier — `node_path` for nodes, `resource_name` (+ `resource_type`) for resources, `prefab_name` for prefabs (same shape as the unified `set_property`). Then `assignments[]` of `{property_name, value}`.

`remove_properties` — N property removals on one target.
  When: cleaning up several custom properties off a node in one shot.
  Args: same identifier args as `set_properties`, but its `assignments[]` entries carry only `property_name` (no `value`).

`create_node` — creates one child at a time (there is no batch node-creation tool). To create several siblings, call `create_node` once per child, then apply each child's properties with a `set_properties` call.
  When: scaffolding a dashboard with 4 gauges, creating a row of buttons, importing a list of layout slots.
  Args: `create_node` takes `node_type`, `node_name`, `parent_path` (one node per call). Per-node properties go through a follow-up `set_properties` on the new node.

WHEN NOT TO BATCH
- Targets share nothing structural — different parents, different kinds, unrelated workflows. Singleton calls keep the intent clear; batching unrelated ops obscures it.
- You depend on the value of an earlier write to compute the next one. Batches run independently; the second item can't read the first's outcome.
- Only one item. Singleton is shorter to format and reads cleaner in the chat trail.

PARTIAL-FAILURE RESPONSE
Per-item failure does NOT abort the batch. The response carries:
  data: { applied: 3, failed: 2, errors: [ { index, target, code, message }, ... ] }

Read `errors[]` and retry only the listed items — the ones already `applied` are done, no need to re-run them.

If every item fails (zero applied) the envelope flips to `ok=false` with a summary in `error.message` — same semantics as any other tool's hard failure: inspect the per-item codes and fix the inputs.

CHEAT SHEET
- Multiple properties, same target  →  `set_properties`
- Multiple children, same parent    →  repeated `create_node` calls (one per child), then `set_properties` per child. No batch node-creation tool exists.
- Multiple properties to remove     →  `remove_properties`
- Anything else                     →  singleton tools — clarity beats parallelism here.
