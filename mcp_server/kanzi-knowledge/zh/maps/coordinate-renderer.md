---
title: Using the Coordinate Renderer node
description: Use the Coordinate Renderer node to place a child node on a map at given coordinates. For example, y
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Using the Coordinate Renderer node 
Use the Coordinate Renderer node to place a child node on a map at given coordinates. For example, you can render a navigation marker.
You can use the Prefab Object Renderer similarly to the Coordinate Renderer. Their difference is that the Prefab Object Renderer instantiates a prefab on a map at given coordinates. See Using the Prefab Object Renderer node.
Learn how to use the Coordinate Renderer node to create a navigation marker by completing a tutorial. See Tutorial: Navigation. ![../../_images/navigation-marker-oriented-preview1.png](../../_images/navigation-marker-oriented-preview1.png) 
## Creating a Coordinate Renderer using the Palette 
You can use the Palette to create a Coordinate Renderer node that renders a navigation marker.
To create a Coordinate Renderer using the Palette:
- 
In the Node Tree, select the Map View node where you want to render a navigation marker.
For example, select a Map View node where you already created a Route Renderer node that renders a route. See Using the Route Renderer node. ![../../_images/node-tree-map-view1.png](../../_images/node-tree-map-view1.png) 
- 
In the Kanzi Studio main menu, select Kanzi Maps > Palette. ![../../_images/kanzi-maps-palette-menu2.png](../../_images/kanzi-maps-palette-menu2.png) 
- 
When Kanzi Studio asks whether you want to import assets, click Yes. ![../../_images/import-assets1.png](../../_images/import-assets1.png) 
- 
In the Kanzi Maps Palette, select Navigation marker and click Create. ![../../_images/palette-create-navigation-marker.png](../../_images/palette-create-navigation-marker.png) 
- 
In the Confirm modifications dialog, click Apply Modifications to let Kanzi Studio modify your project as needed to render the content that you selected.
Kanzi Studio creates in the Map View node a Coordinate Renderer node named NavigationMarker. The NavigationMarker node positions a navigation marker using the KanziMaps_Navigation Navigation Data Source to provide the coordinates and orientation. See Using the Navigation Data Source.
The NavigationMarker > MarkerRoot > OrientationHelper > Marker Plane node renders the navigation marker using the KanziMaps > Phong > Route_DynamicStroke material. ![../../_images/node-tree-navigation-marker.png](../../_images/node-tree-navigation-marker.png) ![../../_images/properties-navigation-marker.png](../../_images/properties-navigation-marker.png) 
Tip
To simulate the navigation along a route, in the Kanzi Maps main menu, select Map Control and on the Navigation tab, click Start/Continue. ![../../_images/preview-map-control-navigation-simulation.gif](../../_images/preview-map-control-navigation-simulation.gif) 
## See also 
Using the Prefab Object Renderer node
Using the Palette
Renderer nodes
Using the Route Renderer node
Using the Navigation Data Source Data Sources Previous Converting between units Contents 
- Using the Coordinate Renderer node 
- Creating a Coordinate Renderer using the Palette
- See also
