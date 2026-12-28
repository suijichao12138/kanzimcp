---
title: Reference — trajectory types
description: All 10 trajectory types in Kanzi Studio with parameter descriptions and usage patterns.
tags: [reference, trajectory, angle, arc, circle, ellipse, line, rectangle, spiral, spline, trapezoid]
source: [docs]
kanzi_version: "4.1.0"
---
TRAJECTORY TYPES REFERENCE
==========================

WHEN TO USE
Trajectories define 3D paths used by layout and list box nodes:

- **Trajectory Layout 2D / 3D** — arranges child nodes along the trajectory
  path. Each child is positioned at an evenly spaced point on the path.
- **Trajectory List Box 3D** — moves items along the trajectory path during
  scrolling or selection.

Use a trajectory when you need to arrange UI elements along a non-rectangular
path: circular menus, arc-shaped selectors, carousels, spiraling lists, or any
layout where items follow a geometric curve.

For simple linear or grid arrangements, use Stack Layout, Grid Layout, or
Flow Layout instead — they are simpler and more performant.

TRAJECTORY TYPES

| Type | Description | Key Parameters | Typical Use |
|---|---|---|---|
| Angle Trajectory | Two straight lines forming an angle | Normal, Length, Angle | V-shaped layouts, folding menus |
| Arc Trajectory | Arc segment in 3D space | Normal, Radius, Angle, ArcAngle | Gauge needles, partial circular menus, fan layouts |
| Circle Trajectory | Full circle in 3D space | Normal, Radius, Angle | Circular menus, carousel selectors, speedometer items |
| Ellipse Trajectory | Full ellipse in 3D space | Normal, RadiusA, RadiusB, Angle | Elliptical menus, oval layouts |
| Line Trajectory | Single straight line | Direction, Length | Linear carousels, horizontal/vertical item strips |
| Rectangle Trajectory | Closed rectangle in 3D space | Normal, Size | Rectangular carousels, frame-style layouts |
| Spiral Trajectory | Spiral path in 3D space | Normal, StartRadius, EndRadius, Height, Revolutions | Spiral menus, spring-shaped lists, album browsers |
| Spline Trajectory | Path defined by imported spline points | Spline (resource reference) | Custom paths from 3D tools, organic curved layouts |
| Trapezoid Trajectory | Closed trapezoid in 3D space | Normal, Length, BackLength, Depth, Smoothness | Perspective-correct carousels, shelf layouts |

Note: Kanzi Studio provides 9 built-in trajectory types plus the Spline
Trajectory which uses an imported spline. The Weighted Trajectory modifier
can adjust spacing along any trajectory but is not a standalone trajectory type.

COMMON PARAMETERS
Most trajectory types share these orientation parameters:

**Normal** (Vector3D) — Sets the plane of the trajectory in 3D space:
- `(1, 0, 0)` — parallel to X axis
- `(0, 1, 0)` — parallel to Y axis
- `(0, 0, 1)` — parallel to Z axis
- `(1, -1, 0)` — diagonal into octants I/II/VII/VIII
- `(0, 1, 1)` — diagonal into octants II/III/V/VIII

**Angle** (float) — Starting point of the trajectory in degrees.

**Radius** / **RadiusA** / **RadiusB** — Size parameters for circular/elliptical
trajectories.

CREATING A TRAJECTORY RESOURCE
Use `create_resource` to create a trajectory in the Library:

```
create_resource(
  resource_category="Trajectories",
  resource_type="Circle Trajectory",
  resource_name="MenuCirclePath"
)
```

Valid `resource_type` values for trajectories:
- `"Angle Trajectory"`
- `"Arc Trajectory"`
- `"Circle Trajectory"`
- `"Ellipse Trajectory"`
- `"Line Trajectory"`
- `"Rectangle Trajectory"`
- `"Spiral Trajectory"`
- `"Spline Trajectory"`
- `"Trapezoid Trajectory"`

After creation, configure parameters via `set_property`:
```
set_property(
  target_kind="resource",
  resource_name="MenuCirclePath",
  resource_type="trajectory",
  property_name="Radius",
  property_value="200"
)
```

```
set_property(
  target_kind="resource",
  resource_name="MenuCirclePath",
  resource_type="trajectory",
  property_name="Normal",
  property_value="0, 1, 0"
)
```

ASSIGNING A TRAJECTORY TO A NODE
After creating the trajectory resource, assign it to a Trajectory Layout or
Trajectory List Box 3D node:
```
set_property(
  target_kind="node",
  node_path="RootPage/MyTrajectoryLayout",
  property_name="Trajectory",
  property_value="MenuCirclePath"
)
```

DETAILED TYPE REFERENCE

ANGLE TRAJECTORY
Creates a path where two straight lines form an angle.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| Length | float | Total length of the trajectory |
| Angle | float | Size of the angle in degrees |

ARC TRAJECTORY
Creates an arc-shaped path (partial circle).

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| Radius | float | Radius of the arc |
| Angle | float | Starting angle in degrees |
| ArcAngle | float | Length of the arc in degrees |

CIRCLE TRAJECTORY
Creates a full circle path. This is the default trajectory type — Kanzi Studio
automatically creates a Circle Trajectory when you create a Trajectory Layout 3D
or Trajectory List Box 3D node.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| Radius | float | Radius of the circle |
| Angle | float | Starting angle in degrees |

ELLIPSE TRAJECTORY
Creates an elliptical path with independent X and Y radii.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| RadiusA | float | Radius on the X axis |
| RadiusB | float | Radius on the Y axis |
| Angle | float | Starting angle in degrees |

LINE TRAJECTORY
Creates a straight-line path. The only trajectory type that uses Direction
instead of Normal.

| Parameter | Type | Description |
|---|---|---|
| Direction | Vector3D | Direction of the line (not Normal) |
| Length | float | Length of the line |

RECTANGLE TRAJECTORY
Creates a closed rectangular path.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| Size | Vector2D | Size on X and Y axes |

SPIRAL TRAJECTORY
Creates a spiral path with configurable radius, height, and revolutions.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| StartRadius | float | Radius at the starting point |
| EndRadius | float | Radius at the endpoint |
| Height | float | Height of the spiral |
| Revolutions | float | Number of revolutions |

SPLINE TRAJECTORY
Creates a path from an imported spline curve. Import the spline from an .fbx
file via File > Import > Import 3D Assets before using this trajectory type.

| Parameter | Type | Description |
|---|---|---|
| Spline | resource reference | Reference to the imported spline resource |

For NURBS curves, adjust tessellation via the Curve Tessellation Detail property
on the imported .fbx asset in Library > Resource Files > 3D Assets. Default
value is 16 subdivisions.

TRAPEZOID TRAJECTORY
Creates a closed trapezoidal path with configurable smoothing.

| Parameter | Type | Description |
|---|---|---|
| Normal | Vector3D | Orientation plane |
| Length | float | Length of the base |
| BackLength | float | Length of the non-parallel sides (controls angle) |
| Depth | float | Depth of the trapezoid |
| Smoothness | float | Roundness of the corners (0 = sharp corners) |

COMPLETE CREATION EXAMPLE
Create a circular menu with 6 items:

Step 1 — Create the trajectory:
```
create_resource(
  resource_category="Trajectories",
  resource_type="Circle Trajectory",
  resource_name="CircularMenuPath"
)
```

Step 2 — Set trajectory parameters:
```
set_property(
  target_kind="resource",
  resource_name="CircularMenuPath",
  resource_type="trajectory",
  property_name="Radius",
  property_value="300"
)
set_property(
  target_kind="resource",
  resource_name="CircularMenuPath",
  resource_type="trajectory",
  property_name="Normal",
  property_value="0, 1, 0"
)
```

Step 3 — Create a Trajectory Layout 3D node:
```
create_node(
  parent_path="RootPage/Scene",
  node_type="Trajectory Layout 3D",
  name="CircularMenu"
)
```

Step 4 — Assign the trajectory:
```
set_property(
  target_kind="node",
  node_path="RootPage/Scene/CircularMenu",
  property_name="Trajectory",
  property_value="CircularMenuPath"
)
```

Step 5 — Add child items:
```
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item1")
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item2")
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item3")
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item4")
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item5")
create_node(parent_path="RootPage/Scene/CircularMenu", node_type="Image 2D", name="Item6")
```

COMMON MISTAKES

1. **Wrong Normal vector.** The Normal determines which plane the trajectory lies
   on. Setting Normal to `(1, 0, 0)` when you want a horizontal circle (XY
   plane) produces a circle in the YZ plane instead. For most UI work, use
   `(0, 1, 0)` for horizontal circles and `(0, 0, 1)` for vertical circles.

2. **Using Direction vs Normal.** Line Trajectory uses `Direction` to orient the
   line; all other types use `Normal`. Passing `Normal` to a Line Trajectory or
   `Direction` to a Circle Trajectory is a no-op.

3. **Zero radius or length.** Setting Radius, Length, or Size to 0 makes the
   trajectory degenerate — all points collapse to the origin. Always use
   positive values.

4. **Not importing spline before creating Spline Trajectory.** The Spline
   Trajectory requires a pre-imported spline resource from an .fbx file. Create
   the Spline Trajectory first, then set its Spline property to reference the
   imported resource.

5. **Forgetting to assign the trajectory to the layout node.** Creating the
   trajectory resource alone does not affect any node. You must set the
   `Trajectory` property on the Trajectory Layout or Trajectory List Box 3D
   node.

6. **Expecting automatic layout on non-trajectory nodes.** Only Trajectory
   Layout 2D/3D and Trajectory List Box 3D nodes use the Trajectory property.
   Other layout nodes (Stack, Grid, Flow, Dock) ignore it.

7. **Trajectory in 2D context.** Trajectories are 3D paths. When using
   Trajectory Layout 2D, the 3D path is projected into 2D. Complex 3D
   trajectories may not produce the expected visual result in a 2D context.
