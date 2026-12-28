---
title: Tag Management Reference
description: Reference for Kanzi Studio tags, tag assignment, and render pass routing using Tag Filter Object Sources.
tags: [tag, tag-filter, render-pass, routing, object-source]
source: [api, docs, plugin]
kanzi_version: "4.1"
---

# Tag Management Reference

## What Are Tags?

Tags in Kanzi Studio are labels that can be assigned to any node in the scene tree. They are stored in the project's TagLibrary and attached to nodes via the `Tags` property (`Properties.Tags`, type `IEnumerable<Tag>`).

Tags serve two main purposes:
1. **Render pass routing** — Tag Filter Object Sources use tags to select which nodes a Draw Objects Render Pass renders.
2. **Scene organization** — Tags help categorize and filter nodes in the scene tree.

## Tag vs. Tag Filter

- **Tag** — A label attached to a node (e.g., "Opaque", "Transparent", "CarBody").
- **Tag Filter** — An Object Source that selects nodes based on their tags. Created via `manage_tags`.

A Tag Filter has two modes:
- **Include** — Only render nodes that have the specified tags.
- **Exclude** — Render all nodes EXCEPT those with the specified tags.

## manage_tags Actions

### list

Lists all tags defined in the project's TagLibrary.

```json
manage_tags(action="list")
```

Response: `Tags in project (3): Opaque, Transparent, CarBody`

### assign

Assigns one or more tags to a node. Tags that don't exist in the TagLibrary are auto-created.

```json
manage_tags(action="assign", node_path="Root/Scene/CarBody", tags=["Opaque", "CarBody"])
```

Response: `Successfully assigned tags [Opaque, CarBody] to node 'Root/Scene/CarBody'.`

### unassign

Removes one or more tags from a node. The tag definition remains in the TagLibrary.

```json
manage_tags(action="unassign", node_path="Root/Scene/CarBody", tags=["CarBody"])
```

Response: `Successfully removed tags [CarBody] from node 'Root/Scene/CarBody'.`

### delete

Deletes a tag definition from the project. This removes the tag from ALL nodes that have it.

```json
manage_tags(action="delete", tag_name="CarBody")
```

Response: `Successfully deleted tag 'CarBody'.`

## Render Pass Routing with Tags

The primary use case for tags is controlling which nodes each Draw Objects Render Pass renders. This enables separate rendering pipelines for opaque objects, transparent objects, post-processing, etc.

### Step-by-Step Workflow

1. **Tag your nodes** by render category:
   ```
   manage_tags(action="assign", node_path="Root/Scene/CarBody", tags=["Opaque"])
   manage_tags(action="assign", node_path="Root/Scene/Glass", tags=["Transparent"])
   ```

2. **Create Tag Filters** for each render category:
   ```
   create_tag_filter(name="OpaqueFilter", include_tags=["Opaque"])
   create_tag_filter(name="TransparentFilter", include_tags=["Transparent"])
   ```

3. **Assign Tag Filters to Draw Objects Render Passes** via `set_property(target_kind='resource')`:
   ```
   set_property(target_kind='resource',
     resource_path="RenderPasses/OpaquePass",
     property_name="ObjectSource",
     value="ObjectSources/OpaqueFilter"
   )
   ```

### Common Tag Categories

| Tag | Purpose |
|-----|---------|
| Opaque | Nodes rendered in the opaque pass |
| Transparent | Nodes rendered in the transparent pass (alpha blending) |
| ShadowCaster | Nodes that cast shadows |
| UI | User interface overlay nodes |
| Background | Background/environment nodes |

## API Details

- Tags are stored in `Project.TagLibrary` (type `TagLibrary`)
- Node tags are accessed via `Properties.Tags` (type `IEnumerable<Tag>`)
- Tag assignment uses `Commands.TagItems(IEnumerable<Tag>, IEnumerable<ProjectItem>)`
- Tags are auto-created when assigned to a node if they don't exist in the TagLibrary
- Deleting a tag removes it from all nodes that have it
