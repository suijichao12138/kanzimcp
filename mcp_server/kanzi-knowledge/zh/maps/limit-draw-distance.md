---
title: Tutorial: Limit the draw distance
description: In this tutorial, you learn how to control the distance until which you render content on a map. You
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Tutorial: Limit the draw distance 
In this tutorial, you learn how to control the distance until which you render content on a map. You configure the distance of the sky dome horizon and create distance fog to make the horizon look more realistic.
This video shows the result of the tutorial. ![../../_images/completed.gif](../../_images/completed.gif) 
## Assets for the tutorial 
The starting point of this tutorial is the `<KanziWorkspace>/Engine/plugins/maps/tutorials/LimitingDrawDistance/Start/Tool_project/LimitingDrawDistance.kzproj` Kanzi Studio project.
You can find the completed tutorial in the `<KanziWorkspace>/Engine/plugins/maps/tutorials/LimitingDrawDistance/Completed` directory.
In Kanzi Studio, to see the tutorial project in the Preview, in the main menu select Kanzi Maps > Set Up Kanzi Maps. This way, you copy the Kanzi Maps library files to the `Application/bin` directory of the tutorial project.
The starting point project contains the content that you need to complete this tutorial:
- 
Map View node that contains Renderer nodes for sky and ground, park and water areas, roads, and buildings. ![../../_images/map-view-start.png](../../_images/map-view-start.png) 
- 
Materials used by the Renderer nodes. ![../../_images/materials1.png](../../_images/materials1.png) 
## Create distance fog for water and park areas 
In this section, you create distance fog that fades the water and park areas of the map based on their distance from the camera.
To create distance fog for water and park areas:
- 
In Kanzi Studio, open the `<KanziWorkspace>/Engine/plugins/maps/tutorials/LimitingDrawDistance/Start/Tool_project/LimitingDrawDistance.kzproj` project. ![../../_images/start.png](../../_images/start.png) 
- 
In the Kanzi Studio main menu, select Kanzi Maps > Set Up Kanzi Maps.
This way, you copy the Kanzi Maps library files to the `Application/bin` directory of the tutorial project. ![../../_images/set-up-kanzi-maps5.png](../../_images/set-up-kanzi-maps5.png) 
- 
If Kanzi Studio asks whether you want to set the map plugin credentials, click Yes and set up your Mapbox credentials. See Setting up your Mapbox credentials.
- 
In the Node Tree in the Map View node, select the Roads and Buildings nodes, and press the Ctrl H keys.
You quick-hide the roads and buildings to make it easier to see the effect of the changes that you make to the rendering of the water and park areas. ![../../_images/quick-hidden-roads-and-buildings.png](../../_images/quick-hidden-roads-and-buildings.png) ![../../_images/roads-and-buildings-hidden-preview.png](../../_images/roads-and-buildings-hidden-preview.png) 
- 
In the Library > Materials and Textures > Materials, select the KanziMaps > Phong > Water material that sets the appearance of the water areas rendered by the Water node. In the Properties, set the Blend Mode property to Alpha: Premultiplied.
This way, you enable color blending for the material. To make map content fade to the sky, you need blending. ![../../_images/water-material.png](../../_images/water-material.png) ![../../_images/water-material-properties.png](../../_images/water-material-properties.png) 
- 
To see how the water areas blend with the ground, in the Properties, adjust the value of the Blend Intensity property.
For example, set the Blend Intensity to 0.5. ![../../_images/water-blend-intensity-50.png](../../_images/water-blend-intensity-50.png) ![../../_images/water-blend-intensity-preview.png](../../_images/water-blend-intensity-preview.png) 
- 
In the Node Tree, select the Water node. In the Properties, set the Disable Tile Clipping property to disabled.
By default, an Area Renderer node does not clip the geometry to tile boundaries, which causes overlapping of map tiles. By enabling clipping to tile boundaries, you get rid of the grid-like pattern in the water areas. ![../../_images/water-node.png](../../_images/water-node.png) ![../../_images/water-tile-clipping.png](../../_images/water-tile-clipping.png) ![../../_images/tile-clipping-enabled-preview.png](../../_images/tile-clipping-enabled-preview.png) 
- 
In the Node Tree, select the Parks node. In the Properties, set the Disable Tile Clipping property to disabled.
The nodes that render roads and buildings in the project already have this property set to disabled. ![../../_images/parks-node.png](../../_images/parks-node.png) ![../../_images/parks-tile-clipping.png](../../_images/parks-tile-clipping.png) 
- 
In the Library > Materials and Textures > Materials, select the Water material. In the Properties, set the value of the Blend Intensity property back to 1. ![../../_images/water-material.png](../../_images/water-material.png) ![../../_images/water-material-properties.png](../../_images/water-material-properties.png) 
- 
In the Library > Materials and Textures > Material Types > KanziMaps > Fragment Phong material type, double-click the Fragment Shader to open it in the Shader Source Editor.
To create the distance fog, you need:
- 
The distance between the current fragment and the camera.
- 
The distance from the camera at which to blend the fog completely to the sky. You want to be able to set this distance in the material.
- 
The distance between the point where the fog starts to appear and the point where the fog completely blends to the sky. You want to be able to set this distance in the material. ![../../_images/fragment-phong-fragment-shader.png](../../_images/fragment-phong-fragment-shader.png) 
- 
In the Shader Source Editor:
- 
Before the `main` function, declare the `DrawDistance` and `FogDepth` uniforms:```
// Defines the distance where the fog completely blends to the sky. uniform mediump float DrawDistance; // Defines the distance between the point where the fog starts to appear and // the point where the fog completely blends to the sky. uniform mediump float FogDepth; ```

- 
In the end of the shader, replace```
gl_FragColor = vec4(color, baseColor.a) * BlendIntensity; ```

with```
float cameraDistance = length(vViewDirection.xz); float visibility = smoothstep(DrawDistance, DrawDistance - FogDepth, cameraDistance); gl_FragColor = vec4(color, baseColor.a) * BlendIntensity * visibility; ```

To calculate the distance from the camera to the current fragment, you use the `vViewDirection` varying input. The length of the `vViewDirection` vector provides the distance, but the side effect is that the distance between the camera and the ground affects the amount of fog. Sometimes that is desirable, but in the case of a map you want to use the distance along the xz plane. For this reason, you use only the x and z components of the vector to calculate the distance.
You then perform a smooth interpolation that returns a value between 0 and 1 depending on the distance between the current fragment and the camera. The value is 1 from the camera until the point `DrawDistance - FogDepth` where the fog starts to appear. When the distance grows, the value decreases, until it reaches 0 at `DrawDistance` where the fog completely blends to the sky. You multiply the final color with this value.
- 
Click Save.
- 
Create property types for the uniforms that you declared in the fragment shader:
- 
In the Library > Materials and Textures > Material Types, select the KanziMaps > Fragment Phong material type. In the Properties, click Sync with Uniforms. ![../../_images/fragment-phong-red.png](../../_images/fragment-phong-red.png) ![../../_images/fragment-phong-sync-uniforms.png](../../_images/fragment-phong-sync-uniforms.png) 
- 
In the Create Property Type dialog, click Yes to create a property type for the `DrawDistance` uniform. In the Property Type Editor, set:
- 
Is Inherited to enabled
This way, you enable nodes to inherit the value of this property from their ancestor nodes.
- 
Upper Bound to 100 ![../../_images/draw-distance-property-type.png](../../_images/draw-distance-property-type.png) 
- 
Repeat the previous step to create a property type for the `FogDepth` uniform. ![../../_images/fog-depth-property-type.png](../../_images/fog-depth-property-type.png) 
You can now set the draw distance and fog depth in the materials that use the KanziMaps/FragmentPhong material type. ![../../_images/water-material-properties-2.png](../../_images/water-material-properties-2.png) 
- 
In the Node Tree, select the Map View node. In the Properties, add and set:
- 
Material Properties > DrawDistance to 30
Tip
If you want to increase the draw distance beyond this value, you must also increase the values of the Layout Width and Layout Height properties in the Map View node. This way, you increase the size of the area where the map has content.
- 
Material Properties > FogDepth to 8
Because you enabled the Is Inherited setting in the DrawDistance and FogDepth property types, the child nodes of the Map View node inherit the values of these properties. ![../../_images/map-view-node2.png](../../_images/map-view-node2.png) ![../../_images/draw-distance-fog-depth.png](../../_images/draw-distance-fog-depth.png) 
In the Preview, you see that the water areas fade correctly into the distance, but the parks fade to black. ![../../_images/water-fade-preview.png](../../_images/water-fade-preview.png) 
- 
In the Library > Materials and Textures > Materials, select the KanziMaps > Phong > Park material. In the Properties, set the Blend Mode property to Alpha: Premultiplied.
This way, you blend the park areas with the ground. ![../../_images/park-material.png](../../_images/park-material.png) ![../../_images/park-material-blend-mode.png](../../_images/park-material-blend-mode.png) ![../../_images/parks-blend-preview.png](../../_images/parks-blend-preview.png) 
## Create distance fog for buildings and roads 
To create distance fog for buildings and roads:
- 
In the Node Tree, select the Roads and Buildings and press the Ctrl H keys.
In the Preview, you see that the buildings in the distance fade to black. ![../../_images/roads-and-buildings.png](../../_images/roads-and-buildings.png) ![../../_images/buildings-fade-to-black-preview.png](../../_images/buildings-fade-to-black-preview.png) 
- 
In the Library > Materials and Textures > Materials, select the KanziMaps > Phong > Building material. In the Properties, set the Blend Mode property to Alpha: Premultiplied.
This way, you enable color blending for the material that you use to render the buildings.
This is not enough to fix the fading of the buildings. Buildings are opaque and to reduce overdraw, the render passes depth-kill the sky or ground against the building. ![../../_images/building-material-blend-mode.png](../../_images/building-material-blend-mode.png) 
- 
In the Library > Rendering > Render Pass Prefabs > KanziMaps_Default render pass prefab, drag the Gather Lights Render Pass > Disable depth write > Draw Sky render pass after the Clear render pass. ![../../_images/drag-draw-sky.gif](../../_images/drag-draw-sky.gif) ![../../_images/buildings-fade-preview.png](../../_images/buildings-fade-preview.png) 
- 
In the Node Tree, select the Buildings node. In the Properties, set the Tags property to KanziMaps_Opaque_3D_DualPass.
This way, you remove possible flicker in the buildings where they partly fade into the distance.
You change the rendering of the buildings from normal 3D rendering to dual-pass rendering. Kanzi first draws the buildings with a z-only pass to get them into the depth buffer, and then without depth writes, so that only the front-most surfaces survive. This works, because the z-only pass uses a small offset along the z axis to reduce the z-fighting surfaces to rendering as if without z-testing. Only surfaces with significant z-difference get depth killed. ![../../_images/buildings-node.png](../../_images/buildings-node.png) ![../../_images/buildings-tags.png](../../_images/buildings-tags.png) 
- 
Fix the rendering of the roads:
- 
In the Library > Materials and Textures > Material Types > KanziMaps > FragmentPhong_DynamicStroke, open the Fragment Shader for editing. ![../../_images/dynamic-stroke-fragment-shader.png](../../_images/dynamic-stroke-fragment-shader.png) 
- 
In the Shader Source Editor, do the same edits as you did in the fragment shader used by the water and park areas:
- 
Before the `main` function, declare the `DrawDistance` and `FogDepth` uniforms:```
// Defines the distance where the fog completely blends to the sky. uniform mediump float DrawDistance; // Defines the distance between the point where the fog starts to appear and // the point where the fog completely blends to the sky. uniform mediump float FogDepth; ```

- 
In the end of the shader, replace```
gl_FragColor = vec4(color, baseColor.a) * BlendIntensity; ```

with```
float cameraDistance = length(vViewDirection.xz); float visibility = smoothstep(DrawDistance, DrawDistance - FogDepth, cameraDistance); gl_FragColor = vec4(color, baseColor.a) * BlendIntensity * visibility; ```

- 
Click Save.
- 
In the Library > Materials and Textures > Materials > KanziMaps > Phong, select the MajorRoad_DynamicStroke and MinorRoad_DynamicStroke materials. In the Properties, set the Blend Mode property to Alpha: Premultiplied. ![../../_images/road-materials.png](../../_images/road-materials.png) ![../../_images/road-materials-blend-mode.png](../../_images/road-materials-blend-mode.png) 
The roads now fade into the distance as expected. ![../../_images/roads-fade-preview.png](../../_images/roads-fade-preview.png) 
## Add fog to the skydome 
To add fog to the skydome:
- 
In the Node Tree, select the Sky and ground node. In the Properties, click + Add Binding, and in the Binding Editor, set:
- 
Property to KanziMaps.HorizonDistance
- 
Expression To```
{@../DrawDistance} ```

You bind the KanziMaps.HorizonDistance property in the KanziMaps/Sky/SkyAndGroundGradient material to the DrawDistance property in the Map View node. ![../../_images/sky-and-ground-node.png](../../_images/sky-and-ground-node.png) ![../../_images/horizon-distance-binding.png](../../_images/horizon-distance-binding.png) ![../../_images/horizon-distance-binding-preview.png](../../_images/horizon-distance-binding-preview.png) 
- 
In the Library > Materials and Textures > Material Types > KanziMaps > GradientSky, open the Fragment Shader for editing. ![../../_images/gradient-sky-fragment-shader.png](../../_images/gradient-sky-fragment-shader.png) 
- 
In the Shader Source Editor:
- 
Declare the `FogDepth` uniform, just like you did in the fragment shader of the Fragment Phong material type:```
uniform mediump float FogDepth; ```

- 
After the declaration of the `normalizedDir`, add:```
float cameraDistance = length(-normalizedDir.xz * kzCameraPosition.y / normalizedDir.y); float visibility = smoothstep(HorizonDistance, HorizonDistance - FogDepth, cameraDistance); ```

You calculate the amount of fog the same way as you did for the water and park areas, but you handle the distance differently. The GradientSky material type is a raycaster, where the vertex shader calculates the view ray, which the fragment shader casts to either the sky or the ground.
Given that `normalizedDir` is the direction of the ray and `kzCameraPosition` is the starting point, a point along the ray path is: `p = kzCameraPosition + t * normalizedDir`.
To calculate the distance between the fragment and the camera along the xz plane, you need to solve `t` such that `p.y` is 0: `t = -kzCameraPosition.y / normalizedDir.y`.
The xz-vector from the camera to the fragment is `normalizedDir.xz * (-kzCameraPosition.y / normalizedDir.y)`.
- 
Replace```
vec4 color = adjustedSkyHorizon > 0.0 ? mix(SkyHorizonColor, SkyColor, adjustedSkyHorizon) : mix(GroundHorizonColor, GroundColor, adjustedGroundHorizon); ```

with```
vec4 color = mix(mix(SkyHorizonColor, SkyColor, adjustedSkyHorizon), mix(GroundHorizonColor, GroundColor, adjustedGroundHorizon), adjustedSkyHorizon > 0.0 ? 0.0 : visibility); ```

The GradientSky material assigns each fragment to either the sky or the ground. You change this so that in the foggy area you gradually blend from ground to sky using the amount of visibility that you calculated.
The xz-vector calculation can return a negative vector when the direction vector points toward the sky. You add the ternary check to make sure that you do not apply the ground to the middle of the sky.
- 
Click Save.
- 
In the Library > Materials and Textures > Material Types > KanziMaps, select the GradientSky material type. In the Properties, click Sync with Uniforms.
You add the FogDepth property type to the GradientSky material type and to the SkyAndGroundGradient material.
In the Preview, you can see the fog cover the horizon. There is still some yellowish haze in the horizon. This is the result of blending the water over the ground. ![../../_images/gradient-sky-red.png](../../_images/gradient-sky-red.png) ![../../_images/gradient-sky-sync-uniforms.png](../../_images/gradient-sky-sync-uniforms.png) ![../../_images/skydome-fog-initial-preview.png](../../_images/skydome-fog-initial-preview.png) 
- 
In the Node Tree, select the Water node. In the Properties, add a binding and set:
- 
Property to KanziMaps.HorizonDistance
- 
Expression To```
{@../DrawDistance} + 2 ```

With this binding, you extend the draw distance of the water beyond the draw distance of the sky and ground. This way, you get rid of the yellowish haze in the horizon. ![../../_images/water-node.png](../../_images/water-node.png) ![../../_images/water-draw-distance-binding.png](../../_images/water-draw-distance-binding.png) 
In the Preview, when you click and drag the left mouse button to pan the map, you see the map content appear from the fog. ![../../_images/completed.gif](../../_images/completed.gif) 
## See also 
To learn more about using the Area Renderer node, see Using the Area Renderer node.
To learn more about using the Stroke Renderer node, see Using the Stroke Renderer node.
To learn more about using the Structure Renderer node, see Using the Structure Renderer node. Working with … Previous Tutorial: Control map content by zoom level Contents 
- Tutorial: Limit the draw distance 
- Assets for the tutorial
- Create distance fog for water and park areas
- Create distance fog for buildings and roads
- Add fog to the skydome
- See also
