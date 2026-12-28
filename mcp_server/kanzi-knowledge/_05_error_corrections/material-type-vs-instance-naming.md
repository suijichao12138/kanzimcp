---
title: Error — confusing material type name with material instance name
description: create_resource / create_material take the type name. set_property(target_kind='resource') / get_property(target_kind='resource') / find_resource_usages take the instance name.
tags: [error, material, resource, type, instance, naming, create-resource, set-resource-property]
source: [plugin, docs]
kanzi_version: 4.1.0-alpha2
---
Material Type vs Material Instance Naming

SYMPTOM
A resource call returns "resource not found" or silently no-ops, even though the name looks right.

  create_material(material_type = "SmartPhysicallyBased",
                  material_name = "CarBodyMaterial")
  # material created as "CarBodyMaterial"

  set_property(target_kind='resource', resource_name = "SmartPhysicallyBased",   # ← wrong: this is the type name
                        property = "BaseColorFactor",
                        value    = "1, 0, 0, 1")

CORRECTION
Material resources come in two shapes, used in different calls:

  Material type          A template. Examples: SmartPhysicallyBased, SmartPhong, Textured, Unlit.
                         Used when **creating** a material: `create_material(material_type = ..., material_name = ...)`.
                         The type also appears in `list_material_types`.

  Material instance      The actual thing that exists in the project resource library. Its name typically
                         has a `Material` suffix (e.g. `SmartPhongMaterial`) or is whatever name you chose
                         at creation time (e.g. `CarBodyMaterial`).
                         Used for reading and writing properties: `set_property(target_kind='resource', resource_name = "CarBodyMaterial", ...)`.
                         Used for usage lookup: `find_resource_usages(resource_name = "CarBodyMaterial")`.
                         Used as the value of `Node3D.Material` on a mesh.

RULE OF THUMB
  - Creating a resource: pass the **type** name.
  - Doing anything to an existing resource (read, write, delete, find usages, assign): pass the **instance** name.

WHEN UNSURE
  - `list_material_types` — enumerates available types (for create).
  - There is no tool that enumerates material *instances* in a project. To find an existing instance name, either ask the user, or have them select the material in Studio and call `search_entities`.

A common recovery after the confusion: ask the user to select the material in Studio, call `search_entities` to read its name, and retry the failing call with that value. You can also call `find_resource_usages` with a candidate name (the type name with a `Material` suffix is a common Studio default) to confirm whether it exists.

GENERAL RESOURCE PATTERN
This type-vs-instance split applies to other resource families too — textures, brushes, render pass prefabs, state managers. The convention is the same: `create_*` takes the type, everything else takes the instance name.
