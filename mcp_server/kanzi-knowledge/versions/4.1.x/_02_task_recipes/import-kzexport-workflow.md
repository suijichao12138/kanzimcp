---
title: Import kzexport Workflow
description: How to import Kanzi Studio export archives (.kzexport) into a project using the import_kzexport tool.
tags: [import, kzexport, archive, package, material-type]
source: [api, plugin]
kanzi_version: "4.1"
---

# Import kzexport Workflow

The `import_kzexport` tool imports a Kanzi Studio export archive (`.kzexport` file) into the current project.

## What Is a .kzexport File?

A `.kzexport` file is a Kanzi Studio export package that bundles project resources — material types, textures, shaders, and other assets — into a single archive. It is the same format used by Kanzi Studio's **File > Import** dialog.

## When to Use

- The user provides a `.kzexport` file path and wants to import it
- The user mentions importing a Kanzi asset package or template
- The user wants to add pre-built material types or resources from an external package

## Usage

```json
import_kzexport(file_path="C:/packages/MaterialTypes.kzexport")
```

**Parameters:**
- `file_path` (required): Absolute path to the `.kzexport` file.

**Result:** The archive's contents are merged into the current project. Resources appear in their respective libraries (Material Types, Textures, etc.).

## After Import

Once the `.kzexport` is imported, the contained resources are available in the project:

1. **Material types** appear in the Material Types library — create material instances with `create_material`
2. **Textures** appear in the Textures library — bind to material properties with `set_property(target_kind='resource')`
3. **Other resources** (shaders, prefabs, etc.) are accessible via their library paths

## Typical Workflow

1. Import the `.kzexport` file with `import_kzexport`
2. Use `list_resources` or `list_material_types` to discover what was imported
3. Create material instances from imported material types with `create_material`
4. Bind textures and set properties with `set_property(target_kind='resource')`

## API Details

- Uses `Commands.ImportProjectItems(Project targetProject, FileInfo archiveToImport)` from the Kanzi Studio PluginInterface
- The import merges the archive's resources into the target project
- No return value — success is indicated by the absence of an error
