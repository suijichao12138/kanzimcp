---
title: Prefab usage best practices
description: When to use prefabs, how to create and instantiate them, property overrides, and composition with state managers.
tags: [prefab, template, reuse, prefabview, instance, best-practice]
source: [docs, plugin]
kanzi_version: 4.1.0-alpha2
---
Prefab Usage

PURPOSE
Prefabs are reusable node templates stored in the project's prefab library. Editing a prefab propagates to every instance, so they are the right tool for repeated structures (UI items, car wheels, menu entries) and the wrong tool for one-off content.

WHEN TO USE A PREFAB
  Use a prefab            Repeated UI items: list rows, grid cells, buttons on a panel.
                          Repeated 3D parts: four wheels, four doors, fleet of similar objects.
                          Anything you expect to tweak centrally later.
  Don't use a prefab      Unique scene elements: backgrounds, scene roots, one-off UI pages.
                          Top-level scene infrastructure (Viewport, Scene, main Camera).

DIMENSIONS
  2D prefab   Built on a Node2D root. Instantiated via Prefab View 2D.
  3D prefab   Built on a Node3D root. Instantiated via Prefab View 3D.

CREATING
  1. create_prefab(prefab_name, prefab_dimension, root_node_type)
  2. create_node inside the prefab to build the internal structure
  3. set_property(target_kind='prefab') to set default values the instances will inherit

INSTANTIATING
  1. create_node(node_type="Prefab View 2D" or "Prefab View 3D", parent_path=..., node_name=...)
  2. Set the PrefabView's `PrefabTemplate` property (via `set_property(target_kind='node')`) to the prefab resource.
  3. The prefab's structure now appears under the PrefabView node.

PROPERTY OVERRIDES
On an instance, `set_property(target_kind='node')` sets a value that overrides the prefab's default for that instance only. Properties you do not touch keep inheriting from the prefab — if you later change the prefab's default, those un-overridden properties update in the instance. `remove_property(target_kind='node')` on the instance reverts an override and restores inheritance.

NESTED PREFABS
A prefab can contain a PrefabView that references another prefab. This is the standard way to compose complex screens — a CarInteriorCluster prefab that contains four GaugePrefab instances, each of which contains a NeedlePrefab. Avoid cycles (a prefab referencing itself directly or transitively).

WITH STATE MANAGERS
A prefab can own a state manager. Expose a custom property on the prefab root (for example `Gauge.Value`) and bind the state manager to read from it. Each instance sets its own property value, and the state manager inside drives the visuals accordingly. This keeps the prefab self-contained and composable.

COMMON MISTAKES
  Creating a PrefabView but not setting PrefabTemplate — the view renders nothing.
  Editing an instance and expecting the prefab to learn from it — overrides do not propagate upward.
  Using a prefab for a unique element just because the node structure is complex — use a plain node hierarchy instead, prefabs are for multiplicity.
  Duplicating a prefab's node structure rather than instantiating a PrefabView — loses the central-edit benefit.
