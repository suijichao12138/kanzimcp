---
title: Using the Route Data Source
description: The Route Data Source provides data about routes.
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Using the Route Data Source 
The Route Data Source provides data about routes.
Learn how to use the Route Data Source by completing a tutorial. See Tutorial: Navigation. ![../../_images/adding-navigation-completed1.gif](../../_images/adding-navigation-completed1.gif) 
Tip
The Kanzi Maps assets include the KanziMaps_Route Route Data Source. See Using the Kanzi Maps assets.
To create a Route Data Source:
- 
In the Data Sources window, click Create Data Source and set the Data Source Type to Kanzi.Maps.RouteDataSource. ![../../_images/create-data-source2.png](../../_images/create-data-source2.png) ![../../_images/create-route-data-source.png](../../_images/create-route-data-source.png) 
- 
Next to the Route Data Source that you created, click ![reload-data-source](../../_images/reload-data-source1.png) to create these data objects:
- 
primary contains the index of the primary route.
Use this to separate the primary route from alternative routes.
- 
routes contains a list of routes where each route contains:
- 
geometry
- 
duration (seconds)
- 
length (meters)
- 
leg (for each leg of the route)
- 
geometry
- 
duration (seconds)
- 
length (meters)
- 
step (for each step of the leg)
- 
duration
- 
length (meters)
- 
name (road or path name)
- 
geometry
- 
maneuver
- 
instruction
- 
modifier
- 
type ![../../_images/data-sources-route-data-source.png](../../_images/data-sources-route-data-source.png) 
## See also 
Tutorial: Navigation
Using the Kanzi Maps assets
Using the Route Renderer node
Using the Geocoding Data Source
Using the Navigation Data Source
Using the Tile Data Source
Using the XML Data Source Using the Route Renderer node Previous Renderer nodes Contents 
- Using the Route Data Source 
- See also
