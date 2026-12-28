---
title: Tutorial: Filter map content
description: In this tutorial, you learn how to use the Renderer Editor to select the map content that you want t
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Tutorial: Filter map content 
In this tutorial, you learn how to use the Renderer Editor to select the map content that you want to show.
This image shows the result of the tutorial. ![../../_images/filter-map-content-completed.png](../../_images/filter-map-content-completed.png) 
## Assets for the tutorial 
The starting point of this tutorial is the `<KanziWorkspace>/Engine/plugins/maps/tutorials/FilteringMapContent/Start/Tool_project/FilteringMapContent.kzproj` Kanzi Studio project.
You can find the completed tutorial in the `<KanziWorkspace>/Engine/plugins/maps/tutorials/FilteringMapContent/Completed` directory.
In Kanzi Studio, to see the tutorial project in the Preview, in the main menu select Kanzi Maps > Set Up Kanzi Maps. This way, you copy the Kanzi Maps library files to the `Application/bin` directory of the tutorial project.
## Show roads 
In this section, you add roads to the map.
To show roads:
- 
In Kanzi Studio, open the `<KanziWorkspace>/Engine/plugins/maps/tutorials/FilteringMapContent/Start/Tool_project/FilteringMapContent.kzproj` project.
The project contains an orthographic 2D map with Area Renderer nodes that render parks, water areas, and buildings.
- 
In the Kanzi Studio main menu, select Kanzi Maps > Set Up Kanzi Maps.
This way, you copy the Kanzi Maps library files to the `Application/bin` directory of the tutorial project. ![../../_images/set-up-kanzi-maps4.png](../../_images/set-up-kanzi-maps4.png) 
- 
If Kanzi Studio asks whether you want to set the map plugin credentials, click Yes and set up your Mapbox credentials. See Setting up your Mapbox credentials.
- 
In the Node Tree in the MapView node, create a Stroke Renderer node and name it Major roads.
Use the Stroke Renderer node to render roads, rivers, and borders. The Stroke Renderer renders stroked 2D and 3D line string geometry and stroked 2D polygons. ![../../_images/major-roads-node1.png](../../_images/major-roads-node1.png) 
- 
In the Properties, add and set:
- 
Tags to KanziMaps_2D
This way, you let the render passes know that this node renders 2D content.
- 
Stroke Material to KanziMaps/Phong/MajorRoad_DynamicStroke
This material supports dynamic stroke width.
- 
Dynamic Stroke Width to enabled
This way, you enable Kanzi Maps to vary the width of the road in the shader. ![../../_images/major-roads-properties.png](../../_images/major-roads-properties.png) 
- 
Select Kanzi Maps > Renderer Editor.
Use the Renderer Editor to set layer and metadata filters that define the map features that a Renderer node renders. ![../../_images/kanzi-maps-renderer-editor-menu.png](../../_images/kanzi-maps-renderer-editor-menu.png) 
- 
In the Renderer Editor, set Layer to road.
Make sure that the Major roads node is selected in the Node Tree.
Kanzi Studio sets in the Major roads node the Stroke Layer Filter property to road.
This way, you set the Major roads node to render on the map all line string content in the `road` layer. The `road` layer contains also polygon and point geometry, but these are not rendered, because the Stroke Renderer node:
- 
Has the Stroke Polygons property disabled by default and does not render polygons.
- 
Does not support rendering points. ![../../_images/renderer-editor-road-layer.png](../../_images/renderer-editor-road-layer.png) ![../../_images/major-roads-stroke-layer-filter.png](../../_images/major-roads-stroke-layer-filter.png) ![../../_images/roads-preview-initial.png](../../_images/roads-preview-initial.png) 
## Show only major roads 
In this section, you filter the map content so that instead of showing all roads on the map, you show only major roads.
To show only major roads:
- 
In the Node Tree, select the Major roads node. In the Renderer Editor in the Metadata Filter:
- 
Next to all match, click ![renderer-add-filter](../../_images/renderer-editor-add.png) and select the is one of rule. ![../../_images/renderer-editor-add-rule.png](../../_images/renderer-editor-add-rule.png) ![../../_images/major-roads-is-one-of.png](../../_images/major-roads-is-one-of.png) 
- 
Click bike_lane and set the key to class. ![../../_images/major-roads-select-class.png](../../_images/major-roads-select-class.png) 
- 
Next to class is one of click ![renderer-add-filter](../../_images/renderer-editor-add.png) to add a value. ![../../_images/class-is-one-of-new-value.png](../../_images/class-is-one-of-new-value.png) ![../../_images/class-is-one-of-motorway.png](../../_images/class-is-one-of-motorway.png) 
Tip
In the metadata filter editor, hover over an item in the field menu to see its description generated from the Mapbox documentation. ![../../_images/class-documentation-tooltip.png](../../_images/class-documentation-tooltip.png) 
The Major roads node now renders only high-speed grade-separated highways. ![../../_images/motorways-in-preview.png](../../_images/motorways-in-preview.png) 
- 
In the class is one of rule, add these fields:
- 
primary to render major highways that link large towns.
- 
secondary to render highways that link large towns.
- 
tertiary to render roads that link small settlements, or the local centres of a large town or city.
- 
trunk to render important roads that are not motorways.
Tip
To edit the metadata filter, use these keyboard shortcuts:| 
Action| 
Shortcut| | 
Move the keyboard focus in the list of rules and values.| 
↑ (Up Arrow) and ↓ (Down Arrow) keys| | 
Add a value after the selected value.| 
Tab key| | 
Copy the selected rule or value.| 
Ctrl C keys| | 
Cut the selected rule or value.| 
Ctrl X keys| | 
Paste the selected rule or value.| 
Ctrl V keys| | 
Remove the selected rule or value.| 
Delete key| ![../../_images/class-is-one-of-primary.png](../../_images/class-is-one-of-primary.png) ![../../_images/major-roads-metadata-filter.png](../../_images/major-roads-metadata-filter.png) 
Kanzi Studio sets in the Major roads node the Stroke Metadata Filter property to the expression that matches the filter that you created in the Renderer Editor:```
class == {motorway, primary, secondary, tertiary, trunk} ```

The map now shows all major roads, including those in underwater tunnels. ![../../_images/major-roads-stroke-metadata-filter.png](../../_images/major-roads-stroke-metadata-filter.png) ![../../_images/major-roads-preview.png](../../_images/major-roads-preview.png) 
- 
In the Renderer Editor:
- 
Next to all match, click ![renderer-add-filter](../../_images/renderer-editor-add.png) and select the is not rule.
- 
Set the key to structure.
- 
Set the value to tunnel.
The map now shows all major roads, except for the ones in tunnels. ![../../_images/structure-is-not-tunnel.png](../../_images/structure-is-not-tunnel.png) ![../../_images/filter-map-content-completed.png](../../_images/filter-map-content-completed.png) 
## See also 
To learn more about using the Stroke Renderer node, see Using the Stroke Renderer node.
To learn more about using the Renderer Editor, see Using the Renderer Editor. Tutorial: Navigation Previous Tutorial: Getting started with Kanzi Maps Contents 
- Tutorial: Filter map content 
- Assets for the tutorial
- Show roads
- Show only major roads
- See also
