---
title: Recipe — find what uses a resource before deleting or replacing it
description: Use find_resource_usages to avoid breaking dangling references when removing or modifying a resource.
tags: [recipe, resource, usage, delete, replace, reference, cleanup]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Find Resource Usages

WHEN TO USE
  - The user asks to delete a resource ("remove that material", "clean up unused textures").
  - The user asks to replace one resource with another across the project.
  - You suspect a resource is orphaned and want to confirm before deleting.
  - A resource is behaving unexpectedly and you want to know everywhere it's used to understand the symptom.

WHAT `find_resource_usages` COVERS
The tool scans the full project for references to a named resource:
  - Scene node properties (e.g. Node3D.Material, Image2D.Image).
  - Prefab node properties.
  - Other resources that compose (e.g. a Brush that references a Texture).
  - Resource library entries that re-export.

It returns each usage with the owning node or resource path and the property where the reference lives.

TYPICAL WORKFLOW

  1. Establish the resource name. Many tools take a resource name — use the instance name, not the type name (see property-discovery).

  2. Call `find_resource_usages(resource_name = "CarBodyMaterial")`.

  3. Interpret the result:
       - Empty list → safe to delete (but a final user confirmation is good practice).
       - Single usage → replacing on that one node, or deletion with user consent, is low-risk.
       - Many usages → this is a hot resource. Replacing or deleting it affects the whole list. Talk to the user before proceeding.

  4. For "replace this resource everywhere" requests:
       Iterate the usages; for each, `set_property(target_kind='node')` (or `set_property(target_kind='resource')`) pointing to the replacement resource.
       After the loop, call `find_resource_usages` on the old resource again — the list should be empty. Then it's safe to delete.

SAFETY-FIRST DELETION
Deleting a resource that still has usages leaves dangling references. Always:
  1. `find_resource_usages` first.
  2. If non-empty, either rewire the usages to a replacement or confirm with the user that the dangling result is acceptable.
  3. Only then call `delete_resource`.

A dangling reference manifests as the consuming node falling back to a default (often invisible or default-magenta in materials), which the user will report as a regression later.

EXAMPLES

  "Is this texture actually used anywhere?"
  → find_resource_usages(resource_name = "OldDashBackgroundTexture")
  → Empty list → tell the user it's unreferenced, ask whether to delete.

  "Replace all uses of DefaultMaterial with CarBodyMaterial"
  → find_resource_usages(resource_name = "DefaultMaterial")
  → For each usage, set the property to "CarBodyMaterial".
  → Re-run find_resource_usages to confirm empty.

  "Why did a dozen nodes turn black?"
  → find_resource_usages(resource_name = <the material they point to>)
  → Review — maybe the material's MaterialType was changed to something that doesn't render without a light, or the MaterialType property is null.

PITFALLS
  - Passing the material type name instead of the instance name — returns no usages because nothing references the type directly that way.
  - Assuming an empty result means "unused project-wide" when the project has multiple `.kzproj` files — the tool scans the open project; other projects are separate.
  - Deleting and then learning via the Preview that something went missing. Do the `find_resource_usages` step before the delete, not after.

RELATED
  property-discovery — resource types vs instances, which name to use where.
