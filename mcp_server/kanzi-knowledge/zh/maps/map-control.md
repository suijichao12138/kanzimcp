---
title: Using the Map Control
description: Use the Map Control to control your map in the Preview. For example, you can zoom and rotate the map
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Using the Map Control 
Use the Map Control to control your map in the Preview. For example, you can zoom and rotate the map, set the map center, control navigation simulation, and save offline map areas and routes.
To open the Map Control, in the Kanzi Studio main menu, select Kanzi Maps > Map Control. ![../_images/map-control-menu1.png](../_images/map-control-menu1.png) 
## Saving a map location 
In the Map Control on the Location tab, you can save map locations. By default, the saved locations include New York and San Francisco. ![../_images/map-control-default-locations.png](../_images/map-control-default-locations.png) 
To save a map location:
- 
In the Kanzi Maps main menu, select Map Control.
- 
In the Map Control on the Location tab, click Save/Edit Location. ![../_images/map-control-save-location.png](../_images/map-control-save-location.png) 
- 
In the popup window, set:
- 
Name to the name that you want to use for the location
- 
Latitude and Longitude to the latitude-longitude coordinates of the location
Tip
To select the location from a map:
- 
In the Kanzi Maps main menu, select User Preferences, and make sure that the Bing Maps Key is set to your Bing Maps key.
To learn how to create a Bing Maps key, see https://docs.microsoft.com/en-us/bingmaps/getting-started/bing-maps-dev-center-help/getting-a-bing-maps-key.
- 
In the location popup, click From Map. ![../_images/location-from-map.png](../_images/location-from-map.png) 
- 
In the Bing Maps dialog either:
- 
Search and select a location from the dropdown.
- 
Double-click anywhere on the map.
Kanzi Maps updates the Latitude and Longitude to the coordinates of the location that you selected. ![../_images/bing-maps-search.png](../_images/bing-maps-search.png) 
- 
Close the Bing Maps dialog.
Click Save. ![../_images/map-control-save-san-diego.png](../_images/map-control-save-san-diego.png) 
## Using offline map tiles 
You can use the Map Control to generate offline map tiles for demonstration purposes.
Note
The generation of offline map tiles and routes for demos is supported by the Mapbox and TomTom backends. Using offline map data in production is not supported.
### Generating offline tiles 
To generate offline tiles:
- 
In the Kanzi Maps main menu, select Settings. ![../_images/kanzi-maps-settings-menu.png](../_images/kanzi-maps-settings-menu.png) 
- 
Go to the Advanced tab and in Offline Tile manager, set:
- 
Folder to the path to the directory where you want to store the offline map tiles
You can use an absolute path or a path relative to the `Application/bin/` directory of your project.
- 
Enabled to enabled
Click OK.
The Preview restarts and Kanzi Studio creates a directory for the offline map tiles in the location that you set in the Folder. The directory contains a subdirectory for your backend.
For example, `Application/bin/offlineTiles/Maps.MapboxBackend/`.
Make sure that you leave the Preview running. ![../_images/settings-offline-tile-manager.png](../_images/settings-offline-tile-manager.png) 
- 
In the Kanzi Maps main menu, select User Preferences, and make sure that the Bing Maps Key is set to your Bing Maps key.
In Kanzi Studio, you select the offline map area from a Bing Maps map.
To learn how to create a Bing Maps key, see https://docs.microsoft.com/en-us/bingmaps/getting-started/bing-maps-dev-center-help/getting-a-bing-maps-key. ![../_images/kanzi-maps-user-preferences-menu.png](../_images/kanzi-maps-user-preferences-menu.png) ![../_images/user-preferences-bing-map-key.png](../_images/user-preferences-bing-map-key.png) 
- 
In the Kanzi Maps main menu, select Map Control. ![../_images/map-control-menu2.png](../_images/map-control-menu2.png) 
- 
Go the Offline Tiles tab and click From Map. ![../_images/map-control-offline-tiles-from-map.png](../_images/map-control-offline-tiles-from-map.png) 
- 
In the Select Area dialog, pan and zoom the map to the area for which you want to store offline map tiles. Click Select Currently Visible Area and close the dialog. ![../_images/bing-map-select-currently-visible-area.png](../_images/bing-map-select-currently-visible-area.png) 
- 
In the Map Control, set the maximum zoom level and name for the offline tile package and click Save. ![../_images/map-control-save-offline-tiles.png](../_images/map-control-save-offline-tiles.png) 
- 
If the number of tiles to fetch is acceptable, click Yes to accept the tile fetch. Your map account can have a limitation on the the number of tiles to fetch.
Kanzi Maps fetches the tiles and stores them in the directory that you set in the Offline Tile manager Folder.
For example, if you use the default offline tiles directory, use Mapbox, and named you offline tile package LowerManhattan, Kanzi Maps stores the tiles in the `Application/bin/offlineTiles/Maps.MapboxBackend/LowerManhattan` directory.
### Using offline tiles 
To use offline tiles:
- 
Delete the cache folder of your map backend.
For example, delete the `Application/bin/mapbox_cache` directory.
This way, you make sure that Kanzi Maps does not fetch from the cache any tiles that you did not save as offline tiles.
- 
In the Kanzi Maps main menu, select Settings and on the Advanced tab, enable the Offline Tile manager.
The offline tile manager goes through all packages in the directory that you set in the Offline Tile manager Folder and generates map areas for the available tiles. ![../_images/settings-offline-tile-manager-enabled.png](../_images/settings-offline-tile-manager-enabled.png) 
- 
To enable the use of the offline tiles, set the Offline mode to enabled in either:
- 
The Settings > Advanced tab. ![../_images/settings-offline-mode-enabled.png](../_images/settings-offline-mode-enabled.png) 
- 
The Map Control > Control tab.
In the Map Control, you can enable and disable the use of offline tiles while the Preview is running. ![../_images/map-control-enable-offline-mode.png](../_images/map-control-enable-offline-mode.png) 
- 
(Optional) To restrict the scrolling of the map to the offline map areas, in the Settings or Map Control, set the Offline bounds to enabled. ![../_images/map-control-enable-offline-bounds.png](../_images/map-control-enable-offline-bounds.png) 
## Using offline routes 
You can use the Map Control to generate offline routes for demonstration purposes.
### Generating offline routes 
To generate offline routes:
- 
In the Kanzi Maps main menu, select Settings. ![../_images/kanzi-maps-settings-menu.png](../_images/kanzi-maps-settings-menu.png) 
- 
Go to the Advanced tab and in Offline Route manager, set:
- 
Folder to the path to the directory where you want to store the offline routes
You can use an absolute path or a path relative to the `Application/bin/` directory of your project.
- 
Enabled to enabled
Click OK.
The Preview restarts and Kanzi Studio creates a directory for the offline routes in the location that you set in the Folder. The directory contains a subdirectory for your backend.
For example, `Application/bin/offlineRoutes/Maps.MapboxBackend/`.
Make sure that you leave the Preview running. ![../_images/settings-offline-route-manager.png](../_images/settings-offline-route-manager.png) 
- 
In the Kanzi Maps main menu, select User Preferences, and make sure that the Bing Maps Key is set to your Bing Maps key.
In Kanzi Studio, you select the offline route from a Bing Maps map.
To learn how to create a Bing Maps key, see https://docs.microsoft.com/en-us/bingmaps/getting-started/bing-maps-dev-center-help/getting-a-bing-maps-key. ![../_images/kanzi-maps-user-preferences-menu.png](../_images/kanzi-maps-user-preferences-menu.png) ![../_images/user-preferences-bing-map-key.png](../_images/user-preferences-bing-map-key.png) 
- 
In the Kanzi Maps main menu, select Map Control and go to the Navigation tab. ![../_images/map-control-menu2.png](../_images/map-control-menu2.png) 
- 
On the Navigation tab, click Add/Edit to open the offline route editing dialog. ![../_images/map-control-add-offline-route.png](../_images/map-control-add-offline-route.png) 
- 
Click From Map. ![../_images/map-control-offline-route-from-map.png](../_images/map-control-offline-route-from-map.png) 
- 
Double-click the map to drop a pin for the start point of the route and click Set Start Point. ![../_images/offline-route-set-start-point.png](../_images/offline-route-set-start-point.png) 
- 
Double-click the map to drop a pin for the end point of the route and click Set End Point. ![../_images/offline-route-set-end-point.png](../_images/offline-route-set-end-point.png) 
- 
Close the map window.
- 
In the Add/Edit dialog, set:
- 
Package to the offline route package in which you want to store this route.
- 
Route to the name that you want to use for this route.
Click Save. ![../_images/map-control-name-offline-route.png](../_images/map-control-name-offline-route.png) 
- 
In the Map Control, click Save Offline. ![../_images/map-control-save-offline-route.png](../_images/map-control-save-offline-route.png) 
### Using offline routes 
To use offline routes:
- 
In the Kanzi Maps main menu, select Settings and on the Advanced tab, enable Offline Route manager.
The offline route manager goes through all packages in the directory that you set in the Offline Route manager Folder and generates the offline routes. ![../_images/settings-offline-route-manager.png](../_images/settings-offline-route-manager.png) 
- 
In the Kanzi Maps main menu, select Map Control and go to the Navigation tab. ![../_images/map-control-menu2.png](../_images/map-control-menu2.png) 
- 
On the Navigation tab, select the offline route for which you want to simulate navigation, and click Start/Continue. ![../_images/map-control-offline-route-start.png](../_images/map-control-offline-route-start.png) 
## See also 
Using offline maps in demos Using the Map View node Previous Using the Kanzi Maps assets Contents 
- Using the Map Control 
- Saving a map location
- Using offline map tiles 
- Generating offline tiles
- Using offline tiles
- Using offline routes 
- Generating offline routes
- Using offline routes
- See also
