---
title: Kanzi Agent User-Intent Map
description: Maps common user requests to the correct knowledge entry and tool sequence. Use this to decide which recipe or concept to retrieve before acting.
tags: [intent-map, user-intent, routing, dispatch, agent, workflow, vehicle, material, render-pass, datasource, binding, node, shader, light]
ignore_refs: [query_datasource, get_property, set_property, set_shader_source, list_triggers, list_render_passes, list_object_sources, create_datasource, set_binding, create_render_pass, reparent_node, get_viewport_screenshot, create_object_source]
---

# Kanzi Agent User-Intent Map

When a user request arrives, match it to the correct row below, then call
`query_knowledge` with the listed entry ID before executing any tools.

| User Intent (English) | Knowledge Entry ID | Primary Tools |
|---|---|---|
| Create a transparent / x-ray car body | `task_recipes/transparent-car-shell` | `create_material`, `set_property`, `create_node` |
| Add car door open/close, headlights on | `task_recipes/vehicle-door-light-workflows` | `set_property`, `manage_trigger`, `set_binding` |
| Add a reflection / mirror floor for the car | `task_recipes/vehicle-reflection-effect` | `create_render_pass`, `create_object_source`, `set_property` |
| Optimize or review render passes | `task_recipes/renderpass-performance-review` | `list_render_passes`, `list_object_sources`, `set_property` |
| Analyze which nodes a DataSource affects | `task_recipes/datasource-binding-impact-analysis` | `query_datasource`, `list_bindings`, `get_property` |
| Create a material (PBR, Phong, Unlit, etc.) | `task_recipes/create-textured-pbr-material` | `create_material`, `set_property` |
| Create a custom shader material | `task_recipes/create-custom-emissive-material` | `create_material_type_with_shaders`, `set_shader_source` |
| Look up car-template function contracts | `domain_concepts/car-template-function-contracts` | `get_property`, `list_bindings`, `list_triggers` |
| Understand render-pass tag routing | `domain_concepts/renderpass-objectsource-tag-routing` | `list_render_passes`, `list_object_sources` |
| Check DataSource runtime timing evidence | `domain_concepts/datasource-runtime-evidence` | `query_datasource`, `get_property` |
| Design an instrument-cluster project | `project_patterns/instrument-cluster-architecture` | `create_node`, `create_datasource`, `set_binding` |
| Design a vehicle/car project | `project_patterns/vehicle-project-architecture` | `create_node`, `create_material`, `create_render_pass` |
| Replace the car model (preserve functions) | `error_corrections/do-not-replace-functional-car-as-single-mesh` | `create_node`, `set_property`, `reparent_node` |
| Verify visual similarity after replacement | `error_corrections/visual-similarity-requires-evidence` | `get_viewport_screenshot`, `get_property` |
| Distinguish static analysis from runtime timing | `error_corrections/static-analysis-is-not-runtime-timing` | `query_datasource`, `get_property` |
| Release acceptance checklist | `best_practices/release-acceptance-gates` | `get_property`, `get_viewport_screenshot` |
| Look up preprocessor definitions for shaders | `domain_concepts/preprocessor-definitions-reference` | `configure_material_type`, `configure_material_type` |
| Create a 2D node hierarchy | `quick_start/bootstrap-project-content` | `create_node`, `set_property` |
| Create a 3D node hierarchy | `quick_start/bootstrap-project-content` | `create_node`, `set_property` |

## How to Use This Map

1. Parse the user request for key nouns and verbs.
2. Find the row whose "User Intent" best matches.
3. Call `query_knowledge` with the listed entry ID.
4. Follow the recipe or concept guidance before calling any tools.
5. If no row matches, fall back to `query_knowledge` with the user's keywords.
