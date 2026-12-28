---
title: Guide — layout strategies for Kanzi UI
description: When to use Dock, Flow, Grid, Stack, and Trajectory layouts in Kanzi, with nesting patterns and responsive design tips.
tags: [guide, layout, dock, flow, grid, stack, trajectory, responsive, ui]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

Layout Strategies for Kanzi UI

WHEN TO USE
The user wants to arrange UI elements — buttons in a row, cards in a grid, a header-content-footer pattern, items along a curve. Choose the layout type based on the arrangement goal.

LAYOUT TYPES OVERVIEW

| Layout Type | Best For | Key Property | 2D/3D |
|---|---|---|---|
| Stack Layout | Items in a single row or column | Direction (X/Y/Z) | Both |
| Grid Layout | Items in rows and columns with fixed cells | Columns, Rows | Both |
| Flow Layout | Items that wrap to next line when space runs out | Direction, Wrapping | Both |
| Dock Layout | Header-footer-sidebar-content patterns (UI chrome) | AttachedTo (Left/Right/Top/Bottom/Center) | 2D only |
| Trajectory Layout | Items along a curved path (arc, circle, spiral) | Trajectory resource | 2D only |

STACK LAYOUT — Row or Column
Arranges children along a single axis. The simplest layout.

When to use: toolbar buttons, menu items, form fields stacked vertically.

```
create_node(node_type="Stack Layout 2D", node_name="ButtonRow", parent_path="RootPage")
set_property(target_kind="node", node_path="RootPage/ButtonRow", property_name="StackLayout2D.Direction", value="Right")
```

Key properties:
- `StackLayout2D.Direction` — `Right`, `Down`, `Left`, `Up` (2D); `X`, `Y`, `Z` (3D)
- `StackLayout2D.Reversed` — reverse child order
- Child margins: `HorizontalMargin`, `VerticalMargin`, `DepthMargin`

GRID LAYOUT — Rows and Columns
Arranges children in a fixed grid of rows and columns.

When to use: dashboard tiles, icon grid, keypad, calculator buttons.

```
create_node(node_type="Grid Layout 2D", node_name="KeyPad", parent_path="RootPage")
set_property(target_kind="node", node_path="RootPage/KeyPad", property_name="GridLayout2D.Columns", value=3)
set_property(target_kind="node", node_path="RootPage/KeyPad", property_name="GridLayout2D.Rows", value=4)
```

Key properties:
- `GridLayout2D.Columns`, `GridLayout2D.Rows` — grid dimensions
- `GridLayout2D.FixedCellWidth`, `GridLayout2D.FixedCellHeight` — uniform cell size
- Child cells auto-assign in order (left-to-right, top-to-bottom)

FLOW LAYOUT — Wrapping List
Like Stack Layout but wraps children to the next line when they exceed the container width.

When to use: tag clouds, flexible lists, responsive card layouts.

```
create_node(node_type="Flow Layout 2D", node_name="TagList", parent_path="RootPage")
set_property(target_kind="node", node_path="RootPage/TagList", property_name="FlowLayout2D.Direction", value="Right")
```

Key properties:
- `FlowLayout2D.Direction` — primary axis (`Right` or `Down`)
- `FlowLayout2D.HorizontalAlignment`, `FlowLayout2D.VerticalAlignment` — alignment of wrapped rows
- Child margins for spacing

DOCK LAYOUT — UI Chrome Pattern
Docks children to edges of the container. Last child fills remaining space.

When to use: application chrome (toolbar top, sidebar left, status bar bottom, content center).

```
create_node(node_type="Dock Layout 2D", node_name="AppShell", parent_path="RootPage")

// Header docked to top
create_node(node_type="Empty Node 2D", node_name="Header", parent_path="RootPage/AppShell")
set_property(target_kind="node", node_path="RootPage/AppShell/Header", property_name="DockLayout2D.AttachedTo", value="Top")

// Content fills remaining space (last child)
create_node(node_type="Empty Node 2D", node_name="Content", parent_path="RootPage/AppShell")
set_property(target_kind="node", node_path="RootPage/AppShell/Content", property_name="DockLayout2D.AttachedTo", value="Center")
```

Key properties:
- `DockLayout2D.AttachedTo` — `Top`, `Bottom`, `Left`, `Right`, `Center` (per child)
- Last undocked child fills remaining space

TRAJECTORY LAYOUT — Curved Paths
Arranges children along a Trajectory resource (arc, circle, spiral, etc.).

When to use: circular menus, carousels, curved instrument panels.

```
// First create a trajectory resource
create_resource(resource_name="CirclePath", resource_type="Circle Trajectory")
set_property(target_kind="resource", resource_name="CirclePath", resource_type="trajectory", property_name="CircleTrajectory.Radius", value=200)

// Create the layout and assign the trajectory
create_node(node_type="Trajectory Layout 2D", node_name="CircularMenu", parent_path="RootPage")
set_property(target_kind="node", node_path="RootPage/CircularMenu", property_name="TrajectoryLayout2D.Trajectory", value="CirclePath")
```

NESTING LAYOUTS
Layouts can be nested to create complex UI structures:

```
Dock Layout (app shell)
  ├── Stack Layout (horizontal toolbar, docked Top)
  │     ├── Button 2D "File"
  │     ├── Button 2D "Edit"
  │     └── Button 2D "View"
  ├── Grid Layout (content area, Center)
  │     ├── Card "Item 1"
  │     ├── Card "Item 2"
  │     └── Card "Item 3"
  └── Stack Layout (status bar, docked Bottom)
        └── Text Block 2D "Ready"
```

RESPONSIVE DESIGN PATTERNS
- Use Flow Layout for responsive lists that adapt to available width
- Use Dock Layout for fixed chrome + flexible content
- Set `Node2D.HorizontalAlignment` and `Node2D.VerticalAlignment` on child nodes for alignment within layout cells
- Use percentage-based sizing via bindings: `expression: '{@../Node.Width} * 0.5'`

COMMON MISTAKES
1. **Wrong node type**: 2D layouts only work under 2D parents, 3D layouts only under 3D parents. Mixing causes "Node type not allowed" errors.
2. **Missing direction**: Stack Layout defaults may not match your intent. Always set Direction explicitly.
3. **Grid overflow**: Adding more children than `Columns * Rows` causes items to overflow invisible. Size the grid appropriately.
4. **Dock order matters**: In Dock Layout, the order children are added determines which edges get claimed first. The last child fills the remainder.
5. **Trajectory missing**: Trajectory Layout requires a Trajectory resource assigned to its `TrajectoryLayout2D.Trajectory` property — without it, children stack at the origin.

query_knowledge: node-types
query_knowledge: trajectory-types-reference
query_knowledge: ui-control-patterns
