---
title: Recipe — create a custom emissive material
description: Author a custom material type with GLSL ES 3.0 shaders when no built-in material fits (e.g. animated emissive, procedural pattern).
tags: [recipe, material, shader, glsl, emissive, custom, material-type]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Create a Custom Emissive Material

WHEN TO USE
The user wants an effect that the built-in material types don't cover — an animated emissive glow, a procedural stripe pattern, a custom blend between two textures, a fresnel rim glow, etc. If a built-in type can do the job (see the shader-reference and create-textured-pbr-material entries for the catalogue), use that instead — custom shaders are more work to maintain and easier to break.

RULE OF THUMB
  - "Glowing surface that never dims" → built-in material with non-zero Emissive, no custom shader needed.
  - "Glowing surface that pulses over time" → likely custom shader, needs a time uniform.
  - "Surface whose colour depends on viewing angle (fresnel)" → custom shader.
  - "Standard PBR look" → built-in SmartPhysicallyBased, not custom.

PREREQUISITES
  - Call `query_knowledge(query="shader reference")` first. It returns the current GLSL ES 3.0 shader reference, the built-in material type catalogue, and the preprocessor definitions catalogue. Use it to decide whether a built-in fits and, if not, to get the correct vertex attribute names, uniform names, and GLSL patterns.
  - Know which object will use the material — you'll assign it at the end.

STEPS
  1. Author the vertex shader. A minimal pass-through that forwards a UV:

       #version 300 es
       precision highp float;
       precision highp int;
       precision mediump sampler2D;

       in vec3 kzPosition;
       in vec2 kzTextureCoordinate0;

       uniform mat4 kzProjectionCameraWorldMatrix;

       out vec2 vTexCoord;

       void main() {
           gl_Position = kzProjectionCameraWorldMatrix * vec4(kzPosition, 1.0);
           vTexCoord = kzTextureCoordinate0;
       }

  2. Author the fragment shader. Example — pulsing emissive driven by a uniform:

       #version 300 es
       precision highp float;
       precision highp int;
       precision mediump sampler2D;

       in vec2 vTexCoord;

       uniform vec4 EmissiveColor;
       uniform float PulseTime;

       out vec4 fragColor;

       void main() {
           float pulse = 0.5 + 0.5 * sin(PulseTime * 2.0);
           fragColor = vec4(EmissiveColor.rgb * pulse, 1.0);
       }

  3. Create the material type with both shaders in one call:

       create_material_type_with_shaders(
           material_type_name = "PulsingEmissive",
           vertex_shader_source   = <vertex shader source from step 1>,
           fragment_shader_source = <fragment shader source from step 2>,
           create_material = true,
           material_name   = "PulsingEmissiveMaterial")

     The tool creates the material type, adds vertex and fragment shader children, synchronizes uniforms (so `EmissiveColor` and `PulseTime` appear as settable material properties), and optionally creates a material instance.

  4. Set the uniform values on the material instance:

       set_property(target_kind='resource', resource_name="PulsingEmissiveMaterial",
                             property = "EmissiveColor",
                             value    = "1.0, 0.2, 0.0, 1.0")
       set_property(target_kind='resource', resource_name="PulsingEmissiveMaterial",
                             property = "PulseTime",
                             value    = 0.0)

  5. Drive the time uniform — either with a binding to a float property animated by the project, or by the caller updating the material each frame. For a Studio-only demo, binding `PulseTime` to a project-wide time property works; consult binding-expressions.

  6. Assign the material to the mesh:

       set_property(target_kind='node', node_path=<mesh>, property_name="Node3D.Material", value="PulsingEmissiveMaterial")

COMMON FAILURES
  - Fragment or vertex shader compiles but the material is invisible in Preview — the surface usually looks black. Check that `gl_Position` is set in the vertex shader from a valid `kzPosition` uniform chain, and that the fragment shader writes to `fragColor`.
  - Uniforms don't appear as material properties after creation — the shader's `uniform` declarations are either spelled differently than you expect, or the synchronisation didn't pick them up. Re-check the uniform names and, as a last resort, recreate the material type.
  - Preview shows colours that don't change when you set the uniform — either the binding is wrong, or the uniform isn't being updated at runtime (for animated values).

VALIDATION
  - `list_properties(target_kind='resource')` on the created material should show the uniform names as properties.
  - `get_property(target_kind='node', <mesh>, "Node3D.Material")` should return the material instance name.
  - Ask the user to confirm the visual in Preview.

MAINTENANCE WARNING
Custom shaders are harder to maintain across Kanzi versions than built-in material types. If the built-in catalogue can express the effect, use it. If you must go custom, document the shader intent in the material type name and keep the shader minimal — extra uniforms are extra failure modes.
