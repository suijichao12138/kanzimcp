---
title: Recipe — build a car model showcase project from scratch
description: End-to-end recipe for recreating a 3D car showcase project (CarModel) from a blank Kanzi project, covering asset import, PBR material configuration, scene hierarchy, camera, lighting, render pipeline, orbit interaction, and property bindings.
tags: [recipe, car, vehicle, 3d, showcase, pbr, ggx, material, camera, orbit, render-pass, binding, prefab, environment, glass, clearcoat]
source: [curated, docs, plugin]
kanzi_version: 4.1.0
ignore_refs: [ggx, pbr, fov, msaa, hdr, exr, fbx, gltf, hsl, rgba, ao, uv, srt, y, x, z, a, b, v, n, i, e, c, d, f, g, h, k, l, m, o, p, q, r, s, t, u, w, j]
---

Build a Car Model Showcase Project from Scratch

WHEN TO USE
The user wants to create a 3D car product viewer / showcase from a blank Kanzi Studio project, similar to the CarModel reference project. This recipe covers the complete pipeline: importing assets, configuring materials, building the scene hierarchy, setting up camera and lighting, constructing the render pass pipeline, and wiring orbit interaction.

BEFORE STARTING
Call `query_knowledge(query="3D asset import")` and `query_knowledge(query="render pass reference")` to get the latest import workflow and render-pass type catalogue. Do not reconstruct from memory.

STEP 1 — IMPORT 3D ASSETS
Import the car model and background model as prefabs. The `import_3d_asset` tool does NOT have a `prefab_name` parameter — the prefab name is auto-detected from the FBX file. After import, read the tool's response carefully to discover the actual prefab template name:

  import_3d_asset(file_path="<SUV FBX path>", place_in_scene=true)
  import_3d_asset(file_path="<background FBX path>")

IMPORTANT: The prefab_name in the Library is auto-detected from the FBX file and cannot be controlled. After import, read the tool's response carefully — it contains the actual prefab template name (e.g., "Prefab template: 'SUV-0526(1)'"). Use that exact name when referencing the prefab in Prefab Placeholder nodes and set_property calls.

STEP 2 — IMPORT TEXTURES AND CUBEMAPS
Import all required texture resources. The `import_image` tool defaults to `mode="texture"` for standard images — you only need to specify `mode` for HDR/EXR files:

  import_image(file_path="<car paint texture PNG>")           → TireColor, RW_10w_2048, etc.
  import_image(file_path="<wheel normal JPG>")                → wheel_normal
  import_image(file_path="<carbon albedo JPG>")               → Carbon_Albedo
  import_image(file_path="<carbon normal JPG>")               → Carbon_Normal
  import_image(file_path="<caliper alpha PNG>")               → hexa_Alpha
  import_image(file_path="<caliper normal PNG>")              → hexa_Normal
  import_image(file_path="<sky background PNG>")              → sky-bg
  import_image(file_path="<showroom cubemap EXR>", mode="hdr_ibl")  → Showroom_20240805_cube_radiance + irradiance
  import_image(file_path="<sunset cubemap EXR>", mode="hdr_ibl")    → Sunset_2_Legacy_cube_radiance_2

STEP 3 — CREATE MATERIALS
The reference project uses custom material types (GGX_Basic, KanziPBR_Basic, SimpleCarGlass) that are NOT in the Kanzi Studio Asset Library and cannot be loaded via `create_material`. Instead, use the closest built-in equivalents: `SmartPhysicallyBased` for PBR materials and `SmartFragmentPhong` for glass. These auto-configure when you add properties. IMPORTANT: PBR property names depend on the material type — SmartPhysicallyBased uses `RoughnessFactor`/`MetallicFactor`/`BaseColorFactor`, while GGX_Basic/KanziPBR_Basic use `KanziPBR_Roughness`/`KanziPBR_Metalness`/`Diffuse`. Always use `list_properties` to verify available property names after creating a material.

  MATERIAL CATALOG

  CarPaint (SmartPhysicallyBased — built-in PBR, auto-configures):
    create_material(material_type_name="SmartPhysicallyBased", material_name="CarPaintMaterial")
    set_property(target_kind="resource", resource_name="CarPaintMaterial", resource_type="material", property_name="BlendMode", value="OPAQUE")
    ← Set RoughnessFactor and MetallicFactor AFTER Step 10

  Chrome (SmartPhysicallyBased):
    create_material(material_type_name="SmartPhysicallyBased", material_name="ChromeMaterial")
    set_property(target_kind="resource", resource_name="ChromeMaterial", resource_type="material", property_name="BlendMode", value="PREMULTIPLIED_ALPHA")
    ← Set RoughnessFactor and MetallicFactor AFTER Step 10

  Tire (SmartPhysicallyBased):
    create_material(material_type_name="SmartPhysicallyBased", material_name="TireMaterial")
    set_property(target_kind="resource", resource_name="TireMaterial", resource_type="material", property_name="BlendMode", value="OPAQUE")
    ← Set RoughnessFactor and MetallicFactor AFTER Step 10

  Glass (SmartFragmentPhong — built-in Phong, auto-configures):
    create_material(material_type_name="SmartFragmentPhong", material_name="GlassMaterial")
    set_property(target_kind="resource", resource_name="GlassMaterial", resource_type="material", property_name="BlendMode", value="ALPHA")

  IMPORTANT: Material properties must be set using `set_property` with `target_kind="resource"` and `resource_type="material"`. Do NOT use `set_property` with `target_kind="node"` for material properties — materials are resources, not nodes.

STEP 3.5 — BIND TEXTURES TO MATERIALS
Textures imported in Step 2 must be bound to material texture slots. SmartPhysicallyBased auto-configures when texture properties are added. Without binding, imported textures have no effect on material appearance.

  set_property(target_kind="resource", resource_name="CarPaintMaterial", resource_type="material", property_name="BaseColorTexture", value="<car paint texture name from Step 2>")
  set_property(target_kind="resource", resource_name="TireMaterial", resource_type="material", property_name="NormalTexture", value="<wheel normal texture name from Step 2>")

  NOTE: Replace <car paint texture name from Step 2> and <wheel normal texture name from Step 2> with the actual texture resource names returned by the import_image calls in Step 2. Additional texture slots (RoughnessTexture, MetallicTexture, EmissiveTexture, etc.) can be bound the same way depending on the material's needs.

STEP 4 — ASSIGN MATERIALS TO MESH NODES

  1. First, discover mesh nodes inside the prefab:
     list_nodes(node_path=".", depth=10, prefab_name="<actual prefab name from step 1>")

  2. Use rebind_mesh_materials for batch assignment (matches by shared tokens and fallback keywords — CarPaint/Paint/INT/Caliper/Steering → CarPaint, Glass/Emissives → Glass, tire → Tire, EXT/rim/Light/Wiper/Brake/Position → Chrome):
     rebind_mesh_materials(prefab_name="<actual prefab name>", pbr_material_names=["CarPaintMaterial", "ChromeMaterial", "TireMaterial", "GlassMaterial"])

  3. Or assign materials manually using set_property with prefab_name:
     set_property(target_kind="node", node_path="Car/Mesh_RW_CarPaint", prefab_name="<actual prefab name>",
       property_name="Model3D.Material", value="CarPaintMaterial", resource_type="material")

CRITICAL: The property name for mesh material assignment is `Model3D.Material` (for MeshNode/Model3D nodes) or `MeshMaterial` (for PrimitiveMeshNode). When using `set_property` for material references, always include `resource_type="material"` so the tool resolves the reference correctly.

STEP 4.5 — CUSTOM PROPERTY TYPES (MUST BE CREATED BEFORE STEP 5)
The reference project defines custom property types for car control and environment switching. These MUST be created before Step 5, because Step 5 sets Environment_Switch on the Scene node and CarControl.CarColor / CarControl.GlassBlend on the RWCar node. If the property types do not exist first, those set_property calls will fail. Create them with `create_property`:

  create_property(type="float", name="Environment_Switch", category="CarControl", lower_bound=0, upper_bound=1, step=0.001, default_value=0)
  create_property(type="float", name="CarControl.CarColor", category="CarControl", lower_bound=0, upper_bound=1, step=0.001, default_value=1)
  create_property(type="float", name="CarControl.GlassBlend", category="CarControl", lower_bound=0, upper_bound=1, step=0.001, default_value=0.701)

  NOTE: The unified `create_property` tool replaces the deprecated `add_property`. Use `type="float"` to create a float property type. The `name` and `category` parameters are required.

STEP 5 — BUILD SCENE HIERARCHY
Create the scene node tree under the default Screen > RootNode > Viewport 2D. NOTE: The exact path depends on the project template — use list_nodes to discover the actual Viewport 2D path before creating nodes. Common patterns: "Screens/Screen/RootNode/Viewport 2D" or "Screens/Screen/RootPage/Viewport 2D_1".

  Scene (under Viewport 2D):
    create_node(node_type="Scene", node_name="Scene",
      parent_path="<Viewport 2D path from list_nodes>")

  Scene properties:
    set_property(target_kind='node', node_path="...Scene", property_name="Scene.Camera",
      value="...Scene/rotate/Camera")
    set_property(target_kind='node', node_path="...Scene", property_name="Node3D.RenderTransformation",
      value="Scale=1,1,1; Rotation=0,90,0; Translation=0,0,0")  ← 90-degree Y rotation
    set_property(target_kind='node', node_path="...Scene", property_name="Environment_Switch", value=1)

  rotate (Empty Node 3D — orbit pivot):
    create_node(node_type="Empty Node 3D", node_name="rotate",
      parent_path="...Scene")

  Camera (under rotate):
    create_node(node_type="Camera", node_name="Camera",
      parent_path="...Scene/rotate")
    set_property(target_kind='node', node_path="...Camera", property_name="Camera.Fov", value=35)
    set_property(target_kind='node', node_path="...Camera", property_name="Camera.ZNear", value=0.03)
    set_property(target_kind='node', node_path="...Camera", property_name="Camera.ZFar", value=100000)
    set_property(target_kind='node', node_path="...Camera", property_name="Node3D.LayoutTransformation",
      value="Scale=1,1,1; Rotation=-6,0,0; Translation=0,15.23,64.77")

  Light (Prefab Placeholder for Point_light prefab):
    create_node(node_type="Prefab Placeholder 3D", node_name="Light",
      parent_path="...Scene")
    set_property(target_kind='node', node_path="...Light", property_name="Node3DPrefabPlaceholderTemplate",
      value="Point_light")  ← prefab from Step 1 import

  RWCar (Prefab Placeholder for RWCar_Root prefab):
    create_node(node_type="Prefab Placeholder 3D", node_name="RWCar",
      parent_path="...Scene")
    set_property(target_kind='node', node_path="...RWCar", property_name="Node3DPrefabPlaceholderTemplate",
      value="RWCar_Root")
    set_property(target_kind='node', node_path="...RWCar", property_name="Environment_Switch", value=0)
    set_property(target_kind='node', node_path="...RWCar", property_name="CarControl.GlassBlend", value=0.701)
    set_property(target_kind='node', node_path="...RWCar", property_name="CarControl.CarColor", value=1)

  Environment (Prefab Placeholder for Environment prefab):
    create_node(node_type="Prefab Placeholder 3D", node_name="Environment",
      parent_path="...Scene")
    set_property(target_kind='node', node_path="...Environment", property_name="Node3DPrefabPlaceholderTemplate",
      value="Environment")

STEP 6 — ORBIT CAMERA INTERACTION
Create a Scroll View 2D as sibling of Scene under Viewport 2D, then bind its scroll position to the rotate node's RenderTransformation rotation:

  create_node(node_type="Scroll View 2D", node_name="Scroll View 2D",
    parent_path="...Viewport 2D_1")

  Scroll View 2D properties:
    set_property(target_kind='node', property_name="ScrollViewConcept.ScrollBoundsMinimum", value=(-180, 0))
    set_property(target_kind='node', property_name="ScrollViewConcept.ScrollBoundsMaximum", value=(180, 0))
    set_property(target_kind='node', property_name="ScrollViewConcept.LoopingXEnabled", value=true)
    set_property(target_kind='node', property_name="ScrollViewConcept.AllowedScrollAxis", value=1)  (horizontal only)
    set_property(target_kind='node', property_name="Node2D.LayoutTransformation", value="Translation=(0, -3)")
    set_property(target_kind='node', property_name="Node2D.RenderTransformation", value="Translation=(0, 3)")
    set_property(target_kind='node', property_name="Node.Focusable", value=true)

  Binding on rotate node (orbit camera):
    create_binding(item_path="...Scene/rotate",
      item_type="node",
      target_property="Node3D.RenderTransformation",
      property_field="ROTATION",
      expression="a = {../../Scroll View 2D/ScrollViewConcept.ScrollPosition}.x, b = {../../Scroll View 2D/ScrollViewConcept.ScrollPosition}.y, CreateRotation(-CLAMP(-10, 30, b), -a, 0)",
      binding_mode="ONE_WAY")

STEP 7 — EXPOSURE BINDING
Bind the Viewport 2D's Exposure property to its own RenderPass:

  create_binding(item_path="...Viewport 2D_1",
    item_type="node",
    target_property="Exposure",
    property_field="WHOLE_PROPERTY",
    expression="{./Exposure}",
    binding_mode="ONE_WAY")

  Viewport 2D properties:
    set_property(target_kind='node'): Exposure=1
    set_property(target_kind='node'): Node2D.ForegroundHint=1

STEP 8 — RENDER PASS PIPELINE
Build the MainRender render pass prefab:

  Hierarchy:
    MainRender (Group Render Pass) ← prefab root
      RenderSceneColor (Composition Target Render Pass, MSAA=4)
        Clear Render Pass
        Gather Lights Render Pass
        DrawBackground (Draw Objects Render Pass)
        DrawScene (Draw Objects Render Pass)
        DrawTransparent (Draw Objects Render Pass)
        DrawBeams (Draw Objects Render Pass)
        DrawOverlay (Draw Objects Render Pass)
      Blit Render PassTMP (Blit Render Pass)

  Construction:
    create_resource(resource_category="Render Passes", resource_type="Group Render Pass",
      resource_name="MainRender")
    create_resource(resource_category="Render Passes", resource_type="Composition Target Render Pass",
      resource_name="RenderSceneColor", parent_resource_name="MainRender")
    set_property(target_kind='resource', resource_name="RenderSceneColor", resource_type="render pass",
      property_name="CompositionTargetRenderPass.MultisampleLevel", value=4,
      parent_resource_name="MainRender")
    create_resource(resource_category="Render Passes", resource_type="Clear Render Pass",
      resource_name="Clear Render Pass", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Gather Lights Render Pass",
      resource_name="Gather Lights Render Pass", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Draw Objects Render Pass",
      resource_name="DrawBackground", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Draw Objects Render Pass",
      resource_name="DrawScene", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Draw Objects Render Pass",
      resource_name="DrawTransparent", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Draw Objects Render Pass",
      resource_name="DrawBeams", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Draw Objects Render Pass",
      resource_name="DrawOverlay", parent_resource_name="RenderSceneColor")
    create_resource(resource_category="Render Passes", resource_type="Blit Render Pass",
      resource_name="Blit Render PassTMP", parent_resource_name="MainRender")

  Blit binding (Texture0 → Composition Target result):
    create_binding(item_path="MainRender/Blit Render PassTMP",
      item_type="resource",
      resource_type="render pass",
      parent_resource_name="MainRender",
      target_property="BlitRenderPass.Texture0",
      property_field="WHOLE_PROPERTY",
      expression="{../RenderSceneColor/CompositionTargetRenderPass.ResultTexture0}",
      binding_mode="ONE_WAY")

  Blit material:
    set_property(target_kind='resource', resource_name="Blit Render PassTMP", resource_type="render pass",
      property_name="BlitRenderPass.Material",
      value="kzb://runtimeassets/Materials/DefaultBlitMaterial",
      parent_resource_name="MainRender")

  MainRender root Exposure:
    set_property(target_kind='resource', resource_name="MainRender", resource_type="render pass prefab",
      property_name="Exposure", value=1)

  Assign to Viewport:
    set_property(target_kind='node', node_path="...Viewport 2D_1",
      property_name="Viewport2D.RenderPassPrefab", value="MainRender")

STEP 8.5 — IBL ENVIRONMENT SETUP
Without IBL setup, PBR metallic surfaces render black. SceneEnvironmentTexture provides environment reflections, and the preprocessor definitions enable IBL lighting in the shader. This step MUST be done after the Scene node exists (Step 5) and after the IBL cubemap is imported (Step 2).

  set_property(target_kind="node", node_path="...Scene", property_name="SceneEnvironmentTexture", value="<IBL specular cubemap name from Step 2>")
  set_preprocessor_definition(material_type_name="SmartPhysicallyBased", key="KANZI_SHADER_USE_LIGHT_IMAGE_BASED", value=1)
  set_preprocessor_definition(material_type_name="SmartPhysicallyBased", key="KANZI_SHADER_USE_BRDF_LOOKUP_TABLE", value=1)

  NOTE: Replace <IBL specular cubemap name from Step 2> with the actual radiance cubemap resource name returned by import_image in Step 2 (e.g., "Showroom_20240805_cube_radiance"). The irradiance cubemap is automatically resolved by Kanzi from the radiance asset. KANZI_SHADER_USE_LIGHT_IMAGE_BASED enables image-based lighting in the shader, and KANZI_SHADER_USE_BRDF_LOOKUP_TABLE enables the BRDF LUT for accurate PBR specular reflections. BOTH defines must be set together — setting USE_LIGHT_IMAGE_BASED without USE_BRDF_LOOKUP_TABLE causes shader compilation errors (BrdfLookUpTable undeclared).

STEP 10 — PREPROCESSOR DEFINITIONS AND PBR PROPERTIES
SmartPhysicallyBased materials auto-configure when you add properties (RoughnessFactor, MetallicFactor, BaseColorFactor, texture slots). Unlike KanziPBR_Basic/GGX_Basic, Smart materials do NOT require `configure_material_type` calls — they automatically compile the correct shader variant when properties are set. Simply set PBR properties directly:

  set_property(target_kind="resource", resource_name="CarPaintMaterial", resource_type="material", property_name="RoughnessFactor", value=1)
  set_property(target_kind="resource", resource_name="CarPaintMaterial", resource_type="material", property_name="MetallicFactor", value=1)
  set_property(target_kind="resource", resource_name="ChromeMaterial", resource_type="material", property_name="RoughnessFactor", value=1)
  set_property(target_kind="resource", resource_name="ChromeMaterial", resource_type="material", property_name="MetallicFactor", value=1)
  set_property(target_kind="resource", resource_name="TireMaterial", resource_type="material", property_name="RoughnessFactor", value=0.5)
  set_property(target_kind="resource", resource_name="TireMaterial", resource_type="material", property_name="MetallicFactor", value=0)

NOTE: If you use KanziPBR_Basic or GGX_Basic (custom material types from the reference project, NOT available via create_material), you would need set_preprocessor_definition calls. But since we use SmartPhysicallyBased (built-in), this step is simplified.

VERIFICATION CHECKLIST
  [ ] Car model visible in Preview (import + prefab view + material assignment)
  [ ] Camera framing correct (FOV=35, position at Y=15.23, Z=64.77, pitch=-6)
  [ ] Orbit interaction works (drag horizontally rotates car)
  [ ] PBR materials render with environment reflections (cubemap visible on metallic surfaces)
  [ ] Glass transparency visible (BlendMode=ALPHA, GlassBlend=0.701)
  [ ] Render pipeline produces correct output (MSAA=4, Exposure=1)
  [ ] No shader compilation errors (all KANZI_SHADER_* defines set)
  [ ] IBL environment texture assigned to SceneEnvironmentTexture
  [ ] KANZI_SHADER_USE_LIGHT_IMAGE_BASED=1 set on SmartPhysicallyBased
  [ ] Textures bound to material texture slots
  [ ] Gather Lights Render Pass present in pipeline

COMMON FAILURES
  Car appears black.         No environment cubemap or no lights. Set SceneEnvironmentTexture or add a Directional Light.
  Car appears black (IBL).   No environment cubemap or no IBL preprocessor defines. Set SceneEnvironmentTexture and enable KANZI_SHADER_USE_LIGHT_IMAGE_BASED=1 + KANZI_SHADER_USE_BRDF_LOOKUP_TABLE=1 on PBR material types.
  Glass not transparent.     BlendMode not set to ALPHA, or GlassBlend property not wired.
  Shader errors.             Missing KANZI_SHADER_* defines. Use list_preprocessor_definitions to check, then set_preprocessor_definition to fix.
  Car on its side.           Scene has 90-degree Y rotation — this is intentional for the reference project's coordinate system.
  Orbit not working.         Scroll View binding missing or wrong expression. Check the binding on rotate node.
  Materials look flat.       No IBL cubemap assigned to KanziPBR_Tex_Cube_Reflection on metallic materials.
  Textures not visible.      Textures imported but not bound to material slots. Use set_property with target_kind='resource' to bind textures to BaseColorTexture, NormalTexture, etc.
  Prefab Placeholder empty.  Wrong property name: use "Node3DPrefabPlaceholderTemplate" (not "PrefabTemplate"). Wrong node type: use "Prefab Placeholder 3D" (not "Prefab View 3D").
  create_material fails.     "KanziPBR_Basic", "GGX_Basic", "SimpleCarGlass" are NOT in the Asset Library — they are custom material types from the CarModel reference project. Use "SmartPhysicallyBased" for PBR and "SmartFragmentPhong" for glass instead.
  import_image no texture.   Large PNGs may take time to process. The tool waits up to 30s. If timeout, retry after a few seconds.
  Wrong prefab name.         Read the import_3d_asset response carefully — it contains the actual prefab template name. Do not assume the name matches the source file.

TOOL GAPS (current limitations)
  - Material assignment to mesh nodes in prefab templates — RESOLVED: use set_property(target_kind='node') with prefab_name parameter and MeshMaterial property name. The value is the material resource name.
  - HSLAColor properties — RESOLVED: set_property(target_kind='node') now supports HSLA format "Hue=0.53, Saturation=0.03, Luminance=0.095" and JSON {"hue":0.53,"saturation":0.03,"luminance":0.095}
  - SRT3DTransformation structured values — RESOLVED: set_property(target_kind='node') now supports named format "Scale=1,1,1; Rotation=0,90,0; Translation=0,0,0" in addition to JSON object and Srt3D() formats
  - create_material material_name — RESOLVED: create_material now accepts optional material_name parameter for creating multiple materials of the same type with distinct names
  - No tool to create a Composition Target Render Pass as a child of a Group Render Pass prefab (create_resource for render passes needs parent_resource_name support)
  - No tool to create tag-based Object Sources for render pass filtering (create_tag_filter exists but DrawObjectsRenderPass.ObjectSource assignment needs verification)

RELATED ENTRIES
  import-3d-asset              — FBX/glTF import workflow
  create-textured-pbr-material — PBR material creation basics
  render-pass-reference        — render-pass types and properties
  render-pass-quickstart       — minimal pipeline construction
  preprocessor-definitions-reference — KANZI_SHADER_* catalogue
  car-template-function-contracts — vehicle demo contract checklist
  node-types                   — node type reference