---
title: Setting up Kanzi Maps
description: To install Kanzi Maps:
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Setting up Kanzi Maps 
## Installing Kanzi Maps 
To install Kanzi Maps:
- 
Extract the content of the Kanzi Maps package to the `<KanziWorkspace>/Engine/plugins/maps` directory.
If the `plugins` directory does not exist in `<KanziWorkspace>/Engine`, create it.
This way, you install the Kanzi Maps Kanzi Engine plugin that provides the main Kanzi Maps functionality for Kanzi applications.
- 
In the Kanzi Command Prompt, in the `<KanziWorkspace>/Engine/plugins/maps/templates` directory, run the `install_template.bat` script:```
install_template.bat ```

The script installs the Kanzi Maps application template in the `<KanziWorkspace>/Templates` directory. The Kanzi Maps application template enables you to create a Kanzi Studio project where you use the functionality provided by Kanzi Maps.
- 
Copy all dll files from the `<KanziWorkspace>/Engine/plugins/maps/studio_plugin/artifacts/Release` directory to the `%ProgramData%\Rightware\<KanziVersion>\plugins` directory.
If the `plugins` directory does not exist in `%ProgramData%\Rightware\<KanziVersion>`, create it.
This way, you install the Kanzi Maps Kanzi Studio plugin that provides additional Kanzi Studio tools for Kanzi Maps. ![_images/studio-plugin-dlls.png](_images/studio-plugin-dlls.png) 
- 
Open Kanzi Studio.
Kanzi Studio loads the Kanzi Maps Kanzi Studio plugin and adds it to the main menu. ![_images/kanzi-maps-studio-plugin-menu.png](_images/kanzi-maps-studio-plugin-menu.png) 
Tip
When you download a Kanzi Studio plugin from the internet, Windows can block access to the plugin files, which prevents Kanzi Studio from loading the plugin.
If the Kanzi Maps Kanzi Studio plugin does not load in Kanzi Studio:
- 
Open the Kanzi Studio log file```
%USERPROFILE%/AppData/Local/Temp/KanziStudioLogs/KanziStudio.log ```

- 
If the log contains this error message:
`Plugin loading failed for: <PathToPlugin>. Error "Unable to load one or more of the requested types."`
Open Windows PowerShell in the plugin directory, and execute this command:```
Get-ChildItem . -Recurse | Unblock-File ```

This way you unblock all the files in the directory.
- 
Restart Kanzi Studio.
## Setting up your Kanzi Studio project 
To set up your Kanzi Studio project:
- 
Install Kanzi Maps. See Installing Kanzi Maps.
- 
In Kanzi Studio, create a project and in the New Project window, set the Template to Kanzi Maps Application. ![_images/kanzi-maps-application-template.png](_images/kanzi-maps-application-template.png) 
Tip
To add Kanzi Maps to an existing Kanzi Studio project, in the Kanzi Studio main menu, select Kanzi Maps > Set Up Kanzi Maps. ![_images/set-up-kanzi-maps1.png](_images/set-up-kanzi-maps1.png) 
Kanzi Studio creates a project that contains:
- 
In the Library > Kanzi Engine Plugins, the kzmaps plugin that provides the main Kanzi Maps functionality. ![_images/kzmaps-plugin.png](_images/kzmaps-plugin.png) 
- 
In the main menu, the Kanzi Maps Kanzi Studio plugin menu. ![_images/kanzi-maps-studio-plugin-menu.png](_images/kanzi-maps-studio-plugin-menu.png) 
- 
In the Node Tree, a Map View node. See Using the Map View node.
A Map View node is the root of a Kanzi Maps map. For example, the Map View node defines the size, geographic location, and zoom level of a map. ![_images/map-view-node.png](_images/map-view-node.png) 
- 
When Kanzi Studio asks if you want to set credentials for the map backend, click Yes. In Kanzi Maps settings on the General tab in Access token, click Add, and paste your access token to the Key field.
For example, create a Mapbox access token at https://www.mapbox.com/ and paste that token. ![_images/access-token-key1.png](_images/access-token-key1.png) 
- 
Select Kanzi Maps > User Preferences, and set:
- 
Kanzi Maps Installation Directory to the `<KanziWorkspace>/Engine/plugins/maps` directory
- 
(Optional) Bing Maps Key to your Bing Maps key
The Map Control Kanzi Studio tool uses Bing Maps to enable you to pick locations and areas from a map. See Using the Map Control.
To learn how to create a Bing Maps key, see https://docs.microsoft.com/en-us/bingmaps/getting-started/bing-maps-dev-center-help/getting-a-bing-maps-key. ![_images/kanzi-maps-user-preferences-menu.png](_images/kanzi-maps-user-preferences-menu.png) ![_images/user-preferences-installation-directory.png](_images/user-preferences-installation-directory.png) 
## Setting up your Mapbox credentials 
To set up your Mapbox credentials:
- 
Create your Mapbox access token at https://www.mapbox.com/.
- 
In Kanzi Studio, select Kanzi Maps > Settings.
When you make changes in the Kanzi Maps settings, you edit the `<Project>/Application/bin/map_settings.xml` file. ![_images/kanzi-maps-settings-menu.png](_images/kanzi-maps-settings-menu.png) 
- 
In the Kanzi Maps settings on the General tab in Access token, click Add, and paste your access token to the Key field. ![_images/access-token-key1.png](_images/access-token-key1.png) 
## See also 
Tutorial: Getting started with Kanzi Maps
Working with …
Using the Map View node
Using the Map Control Kanzi Maps backend Previous Kanzi Maps 0.5.5 Contents 
- Setting up Kanzi Maps 
- Installing Kanzi Maps
- Setting up your Kanzi Studio project
- Setting up your Mapbox credentials
- See also
