---
title: Setting up your Kanzi Studio project
description: Before you can use Kanzi Particles in your Kanzi application, you must set up your Kanzi Studio proj
tags: [particles, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Setting up your Kanzi Studio project 
Before you can use Kanzi Particles in your Kanzi application, you must set up your Kanzi Studio project.
To set up your Kanzi Studio project:
- 
In Kanzi Studio, open the project where you want to create particles with Kanzi Particles.
- 
In the Library, right-click Kanzi Engine Plugins and select Import Kanzi Engine Plugin. ![_images/import-kanzi-engine-plugin.png](_images/import-kanzi-engine-plugin.png) 
- 
In the `<KanziWorkspace>/Engine/plugins/particles/lib` directory, open the directory of the configuration that you want to use. Select the plugin dll file and click Open.
Kanzi Studio imports the Kanzi Particles plugin to your Kanzi Studio project. The plugin contains the elements that you need to create particle systems in your Kanzi application. ![_images/library-particlesystem-dll.png](_images/library-particlesystem-dll.png) ![_images/properties-particlesystem-dll.png](_images/properties-particlesystem-dll.png) 
- 
In the Kanzi Studio main menu, select File > Import > Import Project, and import the `<KanziWorkspace>/Engine/plugins/particles/assets/ParticleSystemSetup/ParticleSystemSetup.kzproj` project.
The `ParticleSystemSetup.kzproj` contains the material, render pass prefab, and textures that Kanzi Particles uses. ![_images/import-project-menu-option.png](_images/import-project-menu-option.png) 
- 
In the Node Tree, select the Viewport 2D node where you want to use Kanzi Particles. In the Properties, set the Render Pass Prefab property to the Default With Particles render pass.
In your project, you can now create particles using Kanzi Particles. See Getting started with Kanzi Particles. ![_images/node-tree-viewport.png](_images/node-tree-viewport.png) ![_images/viewport-render-pass.png](_images/viewport-render-pass.png) 
## See also 
Getting started with Kanzi Particles Getting started with Kanzi Particles Previous Kanzi Particles 1.0.0-beta5 Contents 
- Setting up your Kanzi Studio project 
- See also
