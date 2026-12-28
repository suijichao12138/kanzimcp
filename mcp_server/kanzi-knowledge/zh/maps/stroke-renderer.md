---
title: Using the Stroke Renderer node
description: Use the Stroke Renderer node to render roads, rivers, and borders. The Stroke Renderer renders strok
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Using the Stroke Renderer node 
Use the Stroke Renderer node to render roads, rivers, and borders. The Stroke Renderer renders stroked 2D and 3D line string geometry and stroked 2D polygons.
Learn how to use the Stroke Renderer node by completing a tutorial. See Tutorial: Filter map content. ![../../_images/filter-map-content-completed1.png](../../_images/filter-map-content-completed1.png) 
## Creating a Stroke Renderer using the Palette 
This section explains how to use the Kanzi Maps Palette to quickly create and set up a Stroke Renderer that renders roads or borders. To learn how to create and set up a Stroke Renderer manually, see Creating a Stroke Renderer manually.
To create a Stroke Renderer using the Palette:
- 
In the Node Tree, select the Map View node where you want to render roads or borders. ![../../_images/map-view-node4.png](../../_images/map-view-node4.png) 
- 
In the Kanzi Studio main menu, select Kanzi Maps > Palette. ![../../_images/kanzi-maps-palette-menu2.png](../../_images/kanzi-maps-palette-menu2.png) 
- 
When Kanzi Studio asks whether you want to import assets, click Yes. ![../../_images/import-assets1.png](../../_images/import-assets1.png) 
- 
In the Kanzi Maps Palette:
- 
Select the type of content that you want to render:
- 
Minor roads
- 
Major roads
- 
Country and state boundaries
For example, select Major roads
- 
(Optional) To render the content with a textured material, set Style to Textured.
- 
Click Create ![../../_images/palette-major-roads.png](../../_images/palette-major-roads.png) 
- 
In the Confirm modifications dialog, click Apply Modifications to let Kanzi Studio modify your project as needed to render the content that you selected. ![../../_images/apply-modifications1.png](../../_images/apply-modifications1.png) 
Kanzi Studio creates in the Map View node a Stroke Renderer node and sets:
- 
Stroke Material to the material that defines the appearance of the geometry rendered by that node.
- 
Stroke Layer Filter to the name of the layer that provides the geometry to render.
For example, if you use Mapbox and create Major roads, Kanzi Studio sets the Stroke Layer Filter to road, which contains the geometry for features such as roads, railways, paths, and their labels. See Supported backends.
- 
Stroke Metadata Filter to the metadata filter expression required to render only specific type of content from the layer.
For example, if you use Mapbox and create Major roads, Kanzi Studio sets the Stroke Metadata Filter to```
class == {motorway, primary, secondary, tertiary, trunk} && structure == {ford, none, bridge} ```

This picks from the `road` layer the classes that render highways and other important roads, and all structures but tunnels.
- 
Stroke Width to the width of the stroke in target projection meters.
- 
Dynamic Stroke Width to enabled.
This enables Kanzi Maps to vary the width of the stroke in the shader. The Stroke Material must support dynamic stroke width. ![../../_images/major-roads-node2.png](../../_images/major-roads-node2.png) ![../../_images/major-roads-properties1.png](../../_images/major-roads-properties1.png) ![../../_images/major-roads-preview1.png](../../_images/major-roads-preview1.png) 
## Creating a Stroke Renderer manually 
This section explains how you can create and set up a Stroke Renderer manually. To learn how to use the Kanzi Maps Palette to quickly render roads or borders, see Creating a Stroke Renderer using the Palette.
### Creating a Stroke Renderer 
In this example, you create a Stroke Renderer node that renders all roads expect for ferry lines, paths, and pedestrian roads. When you build a map, create multiple Stroke Renderer nodes, each of which you set to render different types of roads. That way, you can render different types of roads with different stroke widths and materials.
To create a Stroke Renderer manually:
- 
In the Node Tree, press Alt and right-click the Map View node where you want to render roads and select Stroke Renderer.
For example, create a Stroke Renderer node that you use to render roads, and name it Roads. ![../../_images/create-stroke-renderer.png](../../_images/create-stroke-renderer.png) ![../../_images/node-tree-roads.png](../../_images/node-tree-roads.png) 
- 
In the Properties, set the Stroke Material property to the material that you want to use to set the appearance of the stroke.
If you want to adjust the width of the stroke dynamically, you must use a material that supports that. See Stroke-specific material types.
For example:
- 
In the Library, right-click Materials and Textures and select Load Material Type from Disk. ![../../_images/load-material-type.png](../../_images/load-material-type.png) 
- 
Go to `<KanziWorkspace>/Engine/plugins/maps/assets/MaterialTypes` and load the `KanziMaps_SimpleColor_dynamicStroke.kzmat` material type file.
- 
In the Properties, set the Stroke Material to the KanziMaps_SimpleColor_dynamicStrokeMaterial material.
This material supports dynamic stroke width.
- 
(Optional) If you set the Stroke Material property to a material that supports dynamic stroke width, in the Properties, enable the Dynamic Stroke Width property.
This way you enable Kanzi Maps to vary the width of the route in the shader if the Stroke Material supports that. ![../../_images/properties-road-dynamic-stroke-width.png](../../_images/properties-road-dynamic-stroke-width.png) 
- 
In the Properties, set:
- 
Stroke Layer Filter to the name of the layer that provides the type of content that you want to show.
For example, if you use Mapbox and want to show roads, set Stroke Layer Filter to road. The `road` layer contains lines, points, and polygons for features such as roads, railways, paths and their labels. See Supported backends.
- 
(Optional) Stroke Metadata Filter to the metadata filter expression required to render only specific type of content from the layer.
For example, if you use Mapbox and want to render all roads expect for ferry lines, paths, and pedestrian roads, set it to```
class != {pedestrian, path, ferry} ```

Tip
You can use the Renderer Editor to set layer and metadata filters. See Using the Renderer Editor. ![../../_images/node-tree-roads.png](../../_images/node-tree-roads.png) ![../../_images/properties-roads.png](../../_images/properties-roads.png) ![../../_images/preview-roads-initial.png](../../_images/preview-roads-initial.png) 
- 
Adjust the appearance of the rendering.
For example, adjust the value of the Stroke Width property and the color of the material that you use to render the stroke. ![../../_images/properties-roads-stroke-width-and-material.png](../../_images/properties-roads-stroke-width-and-material.png) ![../../_images/preview-roads-adjusted-appearance.png](../../_images/preview-roads-adjusted-appearance.png) 
### Creating a Stroke Renderer that renders stroke with a textured material 
To create a Stroke Renderer that renders stroke with a textured material:
- 
In the Node Tree, press Alt and right-click the Map View node where you want to render roads and select Stroke Renderer.
For example, create a Stroke Renderer node that you use to render roads, and name it Roads. ![../../_images/create-stroke-renderer.png](../../_images/create-stroke-renderer.png) ![../../_images/node-tree-roads.png](../../_images/node-tree-roads.png) 
- 
In the Properties, set the Stroke Material to the material that you want to use to set the appearance of the stroke.
You must use a material that supports UV coordinates. See Stroke-specific material types.
For example:
- 
In the Library, right-click Materials and Textures and select Load Material Type from Disk. ![../../_images/load-material-type.png](../../_images/load-material-type.png) 
- 
Go to `<KanziWorkspace>/Engine/plugins/maps/assets/MaterialTypes` and load the `KanziMaps_Textured_staticStroke.kzmat` material type file.
- 
In the Properties, set the Stroke Material to the KanziMaps_Textured_staticStrokeMaterial material.
- 
In the Properties, set:
- 
Stroke Layer Filter to the name of the layer that provides the type of content that you want to show.
For example, if you use Mapbox and want to show roads, set Stroke Layer Filter to road. The `road` layer contains lines, points, and polygons for features such as roads, railways, paths and their labels. See Supported backends.
- 
(Optional) Stroke Metadata Filter to the metadata filter expression required to render only specific type of content from the layer.
For example, if you use Mapbox and want to render all roads expect for ferry lines, paths, and pedestrian roads, set it to```
class != {pedestrian, path, ferry} ```

Tip
You can use the Renderer Editor to set layer and metadata filters. See Using the Renderer Editor.
- 
In the Properties, click ![go-to-item](../../_images/go-to-selected-item1.png) next to the Stroke Material property to go to the material, and set:
- 
Blend Mode to Alpha: Automatic
- 
kzTexture to the texture that you want to render on the stroke ![../../_images/properties-textured-static-stroke-material.png](../../_images/properties-textured-static-stroke-material.png) 
- 
Use a render pass prefab that disables depth write for the Stroke Renderer node.
For example:
- 
In the Kanzi Maps main menu, select Import Assets. See Using the Kanzi Maps assets.
- 
In the Node Tree, select the Stroke Renderer node. In the Properties, set the Tags property to KanziMaps_2D.
- 
In the Node Tree, select the Viewport 2D node. In the Properties, set the Render Pass Prefab property to the KanziMaps_Default render pass prefab. ![../../_images/preview-textured-stroke.png](../../_images/preview-textured-stroke.png) 
## Stroke-specific material types 
The default stroke configuration works with most standard materials. To change the width of the stroke dynamically, you need a custom vertex shader. To use UV coordinates, you need custom vertex and fragment shaders.
In the `<KanziWorkspace>/Engine/plugins/maps/assets/MaterialTypes` directory, you can find these material type files:| 
File| 
Description| | 
`KanziMaps_SimpleColor_dynamicStroke.kzmat`| 
Supports dynamic stroke.| | 
`KanziMaps_Textured_staticStroke.kzmat`| 
Supports UV coordinates.| | 
`KanziMaps_Textured_dynamicStroke.kzmat`| 
Supports both dynamic stroke and UV coordinates.| 
The textured stroke material types assume that the stroke texture contains start and end caps. Orient the stroke texture horizontally, and include the caps in the texture so that the length of each cap is half of the height of the texture: \[capLength == height / 2\]
The material type repeats the body of the texture. For example, if the body part of the texture is twice the height of the texture and the width of the stroke is five projected meters, the length of the body is ten meters and the body repeats every ten meters.
## Setting the shape of the stroke 
The Stroke Renderer node by default renders strokes that have round ends and bevelled corners. You can use the Stroke Cap Style and Stroke Join Style properties to set the shape of the stroke.
### Setting the shape of the stroke at the ends of a path 
To set the shape of a stroke at the ends of a path, use the Stroke Cap Style property.
In the Properties, set the Stroke Cap Style to:| 
Round to extend the stroke by a half circle whose diameter is equal to the stroke width.
This is the default value.| ![../../_images/stroke-cap-round.png](../../_images/stroke-cap-round.png) | | 
Square to extend the stroke by a square whose width is half of the stroke width.| ![../../_images/stroke-cap-square.png](../../_images/stroke-cap-square.png) | | 
Butt to not extend the stroke beyond its endpoint.| ![../../_images/stroke-cap-butt.png](../../_images/stroke-cap-butt.png) | 
### Setting the shape of the stroke at corners 
To set the shape of the corner that is formed when the ends of two strokes meet or overlap, use the Stroke Join Style property.| 
Bevel to use a bevelled corner.
This is the default value.
To optimize the amount of geometry that Kanzi Maps generates, use this style whenever it is visually acceptable.| ![../../_images/stroke-join-bevel.png](../../_images/stroke-join-bevel.png) | | 
Round to use a round corner.| ![../../_images/stroke-join-round.png](../../_images/stroke-join-round.png) | 
## Vertex layouts 
When you disable the Dynamic Stroke Width property, the Stroke Renderer node uses this vertex layout:| 
Vertex attribute| 
Description| | 
`kzPosition`| 
Vertex position| | 
`kzNormal`| 
Constant Vector3(0, 1, 0) for 2D line strings, and an actual normal for 3D line strings.| | 
`kzStrokeUVAndLength`| 
An attribute with the components U, V, and W, where:
- 
U is a line lengthwise from -0.5 to 0.0 for the start cap, 1.0 to 1.5 for the end cap, and -2.0 for join inner vertices, and everywhere else from 0 to 1.
- 
V is a line widthwise from 0 to 1.
- 
W is an absolute value that stores the total length of the stroke in projected meters. A negative value indicates cap vertex.| | 
`kzStrokeSegmentTangentAndLengthChange`| 
Tangent that points along the direction of the line segment oriented from the start toward the end.| 
When you enable the Dynamic Stroke Width property, the Stroke Renderer node uses this vertex layout:| 
Vertex attribute| 
Description| | 
`kzStrokeCenterPosition`| 
Line center position.| | 
`kzStrokeExtrusionNormal`| 
An attribute with the components X, Y, and Z, where:
- 
XZ is an extrusion vector, which in combination with stroke width tells where to move the vertex relative to the center position.
- 
Y is the maximum length of the extrusion. To prevent artifacts, do not extrude the vertex beyond this length.| | 
`kzStrokeUVAndLength`| 
An attribute with the components U, V, and W, where:
- 
U is a line lengthwise from -0.5 to 0.0 for the start cap, -1.0 to -1.5 for the end cap, and -2.0 for join inner vertices, and everywhere else from 0 to 1.
- 
V is a stroke-width-relative U offset for non-cap vertices, and for caps the actual V coordinate. U offset is used to correct U coordinate due to effect of line stroke width.
- 
W is an absolute value that stores the total length of the stroke in projected meters. For non-cap vertices negative W marks actual V of 0, and positive W marks actual V of 1.| | 
`kzStrokeSegmentTangentAndLengthChange`| 
An attribute with the components X, Y, and Z, where:
- 
XZ is a tangent vector that points to the direction of the line segment oriented from the start toward the end.
- 
Y is the total stroke length change per stroke width.| 
## Texturing 
These aspects complicate the texturing of stroke:
- 
**Handling of the caps and the body of the stroke**
The U range is separated such that the 0 to 1 range is reserved for the body of the line stroke. This way the body can use a repeating texture. This image shows how U is assigned in vertices of dynamic and static stroke width. With static stroke width `kzTextureCoodinate0.z` is negative when the vertex belongs to a cap.
- 
**Interpolating the U coordinate at joins**
This image shows the geometry of a bevel join.
The inner vertex indicated by a black dot is marked with U value of -2.0. That is, when `kzTextureCoordinate0.x` equals -2.0, in the vertex shader it is known that this vertex is an inner vertex. To interpolate U such that it smoothly interpolates `U0` to `U1` at all points of the join, except for the inner vertex:
- 
Use a three-component varying, where:
- 
The first component is U.
- 
The second component is V.
- 
The third component is 0 for inner vertex, and 1 for all others.
- 
In the vertex shader, premultiply U with the third component.
- 
In the fragment shader, divide the interpolated U by the interpolated third component.
This creates a fan-like gradient for U centered at the inner vertex without the need to further split the geometry.
- 
**Handling the effect of dynamic stroke width to the U coordinate of individual vertices**
This is relevant only for stroke that has dynamic width.
In the above image, the blue area is the join, and the grey areas are the body of the stroke. `U0` is the start value for the join and `U1` is the end value for the join. The size of the join relative to the body changes when the stroke width changes through a uniform. For this reason, the exact values for `U0` and `U1` change when the stroke width varies. When the stroke width increases, `U0` decreases and `U1` increases. To handle this dynamic change of U, the required width-dependent offset is encoded in `kzTextureCoordinate0.y.` To apply the offset, U is moved by `kzTextureCoordinate0.y` multiplied by the stroke width for body vertices.
## Controlling the visibility of content based on zoom level 
To avoid visual clutter in your map, you can show content only at a specific range of zoom levels. Use the Minimum Zoom Level and Maximum Zoom Level properties to set the range of zoom levels at which a tile-based Renderer renders its content.
For example, in the Node Tree, select a Renderer node. In the Properties, add and set the Minimum Zoom Level property to 12.5.
This way, you hide the content rendered by the Renderer when in the Map View node the value of the Zoom Level property is less than 12.5. ![../../_images/minimum-zoom-level.png](../../_images/minimum-zoom-level.png) 
## Clipping geometry to the boundaries of map tiles 
The Disable Tile Clipping property sets whether the Stroke Renderer node clips geometry to the boundaries of map tiles. By default, the Stroke Renderer node clips the geometry.
If overlapping geometry on tile boundaries is not an issue with the material that you use, you can disable clipping by setting the Disable Tile Clipping property to enabled. This can reduce tile processing time.
## See also 
Tutorial: Filter map content
Using the Palette
Using the Renderer Editor
Renderer nodes Using the Structure Renderer node Previous Using the Stroke Mesh Renderer node Contents 
- Using the Stroke Renderer node 
- Creating a Stroke Renderer using the Palette
- Creating a Stroke Renderer manually 
- Creating a Stroke Renderer
- Creating a Stroke Renderer that renders stroke with a textured material
- Stroke-specific material types
- Setting the shape of the stroke 
- Setting the shape of the stroke at the ends of a path
- Setting the shape of the stroke at corners
- Vertex layouts
- Texturing
- Controlling the visibility of content based on zoom level
- Clipping geometry to the boundaries of map tiles
- See also
