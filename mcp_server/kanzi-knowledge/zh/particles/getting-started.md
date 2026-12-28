---
title: Getting started with Kanzi Particles
description: Kanzi Particles defines different types of emitter and affector nodes that you use to create particl
tags: [particles, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Getting started with Kanzi Particles 
Kanzi Particles defines different types of emitter and affector nodes that you use to create particle effects:
- 
Emitter nodes release particles.
Kanzi Particles includes these types of emitter nodes:
- 
Particle Box Emitter emits particles from within a volume the shape of a box or from its surface.
- 
Particle Mesh Emitter emits particles from the surface, vertices, or edges of a mesh.
- 
Particle Sphere Emitter emits particles from within a volume the shape of a sphere or from its surface.
- 
Particle Trail Emitter emits particles from other particles.
- 
Particle Trajectory Emitter emits particles from a point in a spline trajectory.
See Using emitter nodes.
- 
Affector nodes apply force to particles.
Kanzi Particles includes these types of affector nodes:
- 
Particle Attractor Affector pulls particles toward or pushes particles away from itself.
- 
Particle Curl Affector defines an infinite force field that a curl noise function randomly distorts.
- 
Particle Drag Affector reduces the particle speed over time.
- 
Particle Force Affector applies to particles a directional force.
- 
Particle Mesh Affector attracts particles toward the surface of a mesh.
- 
Particle Trajectory Affector attracts particles toward points in the shape of a trajectory.
- 
Particle Vector Field Affector defines a volumetric field of force vectors from an fga file.
- 
Particle Vortex Affector generates a spinning vortex force.
See Using affector nodes.
- 
Collider nodes prevent particles from entering the area defined by a collider node.
The plugin includes this collider:
- 
Particle Wall Collider is an infinite plane through which particles cannot pass.
See Using collider nodes.
By combining different emitter and affector nodes and adjusting their properties, Kanzi Particles provides you with an almost endless amount of possibilities to create particle effects.
## Creating the simplest particle system 
The simplest particle system contains only a particle emitter node.
To create the simplest particle system:
- 
Set up your Kanzi Studio project for Kanzi Particles.
See Setting up your Kanzi Studio project.
- 
In the Node Tree, press Alt and right-click a Scene node and create a Particle System node.
The Particle System node is the root node for all particle nodes. All particle nodes emit or affect particles when they are child or descendant nodes of a Particle System node. ![_images/project-particle-system-node.png](_images/project-particle-system-node.png) 
- 
In the Node Tree, press Alt and right-click the Particle System node that you created in the previous step and create an emitter node.
Emitter nodes release particles.
For example, create a Particle Box Emitter node.
Tip
Kanzi Particles supports hierarchical structures in the scene graph:
- 
The transformation of a parent node is applied to each descendant node.
- 
Affector nodes affect only their parent node and all their sibling nodes. This allows you to limit the scope of affector nodes to specific emitter nodes within a single Particle System node. ![_images/project-particle-box-emitter.png](_images/project-particle-box-emitter.png) ![_images/creating-simplest-particle-system.gif](_images/creating-simplest-particle-system.gif) 
- 
In the Node Tree, select the emitter node that you created. In the Properties, set the Particle Material property to the material that you want to use to render the particles emitted by the emitter node. For example, set the Particle Material property to the ColorOverLifeMaterial material.
Tip
When you define your own material for an emitter node to render particles, these are the minimum requirements for a shader for that material:
- 
Sets either a color or a texture to define the basic look of each particle.
- 
Sets the particles to face to the Camera node which renders the content of the Scene node where the particle system is. ![_images/properties-particle-material.png](_images/properties-particle-material.png) ![_images/creating-simplest-particle-system-coloroverlife.gif](_images/creating-simplest-particle-system-coloroverlife.gif) 
- 
(Optional) In the Properties, add and set the properties of the emitter node to define how the emitter node releases particles. See Using emitter nodes.
## Applying force to particles 
When you want the particles in a particle system to move according to the rules of a force, use affector nodes.
Affector nodes apply force to particles.
To apply force to particles:
- 
Create the simplest particle system. See Creating the simplest particle system.
- 
In the Node Tree, press Alt and right-click the Particle System node that has an emitter node and create an affector node.
For example, create a Particle Attractor Affector node.
Particle Attractor Affector pulls particles toward or pushes particles away from itself.
By applying force to particles, affector nodes make the particles move. ![_images/project-particle-attractor-affector.png](_images/project-particle-attractor-affector.png) ![_images/creating-simplest-particle-system-attractor.gif](_images/creating-simplest-particle-system-attractor.gif) 
- 
(Optional) In the Properties, set the properties of the affector to define how the affector applies force to particles.
## Adjusting the appearance of particles 
You adjust the appearance of particles with a material that you set in an emitter node and by setting the properties of that material.
To adjust the appearance of particles:
- 
In the Node Tree, select the emitter node whose appearance of particles you want to change. In the Properties, set the Particle Material property to the material that you want to use.
For example, set the Particle Material property to ColorOverLifeMaterial. ![_images/properties-particle-material.png](_images/properties-particle-material.png) 
- 
In the Library, in the Materials and Textures > Materials, select the material that your particle emitter uses. From the Properties, drag all the material properties to the Node Tree to the emitter node that you set to use this material. ![_images/coloroverlife-material.png](_images/coloroverlife-material.png) ![_images/coloroverlife-drag-properties.png](_images/coloroverlife-drag-properties.png) 
- 
In the Node Tree, select the emitter node that you set to use the ColorOverLife material. In the Properties, adjust the properties of the material:
- 
Texture sets the texture of particles.
The shader that defines the ColorOverLife material sets the size of a particle. In world units, particle size 1 is 0.1. For comparison, the default width of a Box node is 1 in world units and in the width of that node you can fit 10 particles side by side.
- 
Blend Intensity is the multiplier for the brightness of particles.
- 
Blend Mode sets the mode of transparency to use for particles.
To create transparent particles, set to Alpha: Automatic.
- 
Color Begin Life sets the color of particles when a Particle System creates them.
- 
Color End Life sets the color of particles right before a Particle System destroys them.
- 
DOF Blur Amount is the multiplier for the amount of blur when the particles are out of focus.
- 
DOF Blur Max Amount Far limits the blur effect by setting a certain size of particles when they are far from a Camera node.
- 
DOF Blur Max Amount Near limits the blur effect to setting a certain size of particles when they are close to a Camera node.
This enables you to control the size of particles close to a Camera node, so that they do not take up too much space.
- 
DOF Focus Distance sets the distance of the focal plane.
Kanzi Particles simulates the depth of field by making the particles larger and more transparent when they are out of focus.
- 
Exposure sets the exposure.
The lower the value, the longer the exposure. Exposure is the inverse of Blend Intensity.
- 
Fade Distance sets the distance that is proportional to the DOF Focus Distance property and defines the distance from the Camera node after which the particles become completely invisible.
- 
Fade In Time sets the time that it takes for a particle to become completely visible.
This time is relative to the lifetime of a particle.
- 
Fade Out Time sets the time that it takes for a particle to become completely invisible.
This time is relative to the lifetime of a particle.
- 
Gradient Values set the fading at the edges of particles.
The X property field sets the radius and the Y property field sets the distance of the fade out.
- 
Linear Output when enabled, undoes the gamma correction so that you can correctly render transparent particles on top of each other and apply the gamma correction afterward.
To use this property, you must first render to a texture.
- 
Motion Blur Enable sets whether motion blur is enabled.
This property is enabled by default.
- 
Motion Blur Strength when the Motion Blur Enable property is enabled, sets the multiplier for stretching in the direction of the movement of a particle to achieve a blur effect.
- 
Texture Over Life Enable enables whether you can set the color of particles over their lifetime using colors from a texture that you set in the Texture Over Life property.
- 
Texture Over Life when the Texture Over Life Enable property is enabled, reads during the lifetime of a particle the texture set in this property from left to right and uses the color from that texture.
The recommended height for the texture is 1 pixel. If the texture is higher than 1 pixel, the shader reads only the center pixel and takes the color according to the current age of a particle. This property is disabled by default.
## Controlling your particle system 
You can control the particles in a Particle System node in these ways:
- 
Change the behavior of particles in a Particle System.
For example, when you use more than one emitter or affector, you can achieve different results by enabling and disabling emitters and affectors.
To change the behavior in a Particle System node, in the Node Tree, select an emitter or an affector node and in the Properties, set the Enabled property. ![_images/properties-enabled-affector.png](_images/properties-enabled-affector.png) 
- 
Control the time in a Particle System.
For example, you can slow down or speed up the movement of particles and animations within a Particle System node.
To control the time in a Particle System node, in the Node Tree, select a Particle System node and in the Properties, set the Time Multiplier property. Values lower than 1 slow down and values higher than 1 speed up the time in a Particle System node. When you want to use the Time Multiplier property to control the speed of keyframe animations, use the Particle Animation Player node component. ![_images/properties-time-multiplier.png](_images/properties-time-multiplier.png) ![_images/particle-animaton-player.png](_images/particle-animaton-player.png) 
- 
Disabling a Particle System.
When a Particle System node is not visible, Kanzi Particles automatically disables that Particle System node. When a Particle System node is disabled, it stops showing the particles from its emitter nodes, resets all emitter nodes, and frees the memory used by that Particle System node.
To manually control when a Particle System node is enabled, in the Node Tree, select a Particle System node and in the Properties, add and set:
- 
Disable When Not Visible to disabled
- 
Enabled to either enabled or disabled to control whether that Particle System node is enabled. ![_images/properties-particle-system-enabled.png](_images/properties-particle-system-enabled.png) 
## Rendering partially transparent particles 
When you want the nodes behind particles to remain visible and prevent the particles from occluding each other, create and configure render passes to render the particles as partially transparent. ![_images/render-partially-transparent.gif](_images/render-partially-transparent.gif) 
To render partially transparent particles:
- 
Set up your Kanzi Studio project for Kanzi Particles.
See Setting up your Kanzi Studio project.
- 
Make sure that the Viewport 2D node that contains the Particle System node with the emitter node whose particles you want Kanzi to render partially transparent has the Render Pass Prefab property set to the Default With Particles render pass. ![_images/node-tree-viewport.png](_images/node-tree-viewport.png) ![_images/viewport-render-pass.png](_images/viewport-render-pass.png) 
- 
In the Node Tree, select a Particle System node in which you want to create partially transparent particles. In the Properties, next to the Tags property, click the Tags, select the Particles tag, and press the Enter key.
If you want to create partially transparent particles only for specific emitter nodes, add the Particles tag to those emitter nodes.
For example, create a Particle System node with a Particle Box Emitter node, and to the Particle Box Emitter node add the Particles tag. A render pass in the Default With Particles render pass prefab uses the Tag Filter named Particles to collect the emitter nodes whose particles you want to be partially transparent. ![_images/project-particle-box-emitter.png](_images/project-particle-box-emitter.png) ![_images/properties-particle-box-emitter-tags-transparent.png](_images/properties-particle-box-emitter-tags-transparent.png) 
## Rendering particles as 3D meshes 
In addition to rendering particles as billboard sprites, you can render particles as 3D meshes. To see an example use of rendering particles as 3D meshes, in the Kanzi Particles example project in the `<KanziWorkspace>/Engine/plugins/particles/examples` directory, open the Effects category.
To use a mesh for 3D particles, the mesh must meet these requirements:
- 
You must import the mesh to your Kanzi Studio project without optimization. If you want to use a mesh that you already imported with optimization, remove the mesh and import it again without optimization.
To set Kanzi Studio to import meshes without optimization, select Edit > User Preferences and in the Advanced tab, disable the Optimize mesh vertices in FBX models setting.
- 
The mesh data must be available in both GPU and RAM.
To set the mesh data to be available in both GPU and RAM, in the Library > Meshes, select the mesh that you want to use, and in the Properties, set the GPU Memory Type property to GPU and RAM.
- 
The mesh data attributes type must be Float.
To set the mesh data attributes type, in the Library > Meshes, double-click the mesh for which you want to set the data type of attributes and in the Mesh Attributes Editor, in the Data Type column, set all attributes to Float.
To render particles as 3D meshes:
- 
In the Node Tree, select an emitter node whose particles you want to render as 3D meshes. In the Properties, add and set:
- 
Renderer Type to Mesh Particle Renderer
- 
Particle Mesh to the mesh that you want to use for the particles
- 
Use the Legacy Render Pass to render the particles.
In shaders, these instance data are available.| 
Attribute| 
Description| | 
`attribute vec3 kzPosition`| 
Contains the mesh vertex positions.| | 
`attribute vec3 kzNormal`| 
Contains the mesh vertex normals.| | 
`attribute vec3 pdPosition`| 
Contains the particle instance position.| | 
`attribute vec2 pdScale`| 
Contains the particle instance scale and normalized lifetime values in the x and y components respectively.| | 
`attribute vec3 pdMotion`| 
Contains the particle instance motion vector.| 
## Debugging a particle system 
To debug your particle system, in the Node Tree, select the emitter node that you want to debug and in the Properties, enable:
- 
Infinite Lifetime
When you enable this property, the particles from that emitter stay alive indefinitely.
- 
Single Shot
When you enable this property, that emitter emits all its particles at once. ![_images/properties-infinite-lifetime-single-shot.png](_images/properties-infinite-lifetime-single-shot.png) 
## See also 
Setting up your Kanzi Studio project Working with… Previous Setting up your Kanzi Studio project Contents 
- Getting started with Kanzi Particles 
- Creating the simplest particle system
- Applying force to particles
- Adjusting the appearance of particles
- Controlling your particle system
- Rendering partially transparent particles
- Rendering particles as 3D meshes
- Debugging a particle system
- See also
