---
title: Shader reference
description: GLSL ES 3.10 shader writing guide for Kanzi material types, uniforms, and attributes.
tags: [shader, glsl, material, uniform, attribute, vertex, fragment]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Kanzi Shader Reference for Material Type Creation

GLSL VERSION AND PRECISION
All Kanzi shaders use GLSL ES 3.10. Every shader must start with:
  #version 310 es

(Kanzi compiles material-type shaders to SPIR-V, which rejects ES versions
below 310 with "ES shaders for SPIR-V require version 310 or higher".)
  precision highp float;
  precision highp int;
  precision mediump sampler2D;

VERTEX SHADER STRUCTURE
A Kanzi vertex shader transforms vertices and passes data to the fragment shader.

Built-in vertex attributes (use as 'in' variables):
  in vec3 kzPosition;           - Vertex position in object space
  in vec3 kzNormal;             - Vertex normal
  in vec4 kzTangent;            - Vertex tangent (xyz=tangent, w=handedness)
  in vec2 kzTextureCoordinate0; - First texture coordinate set
  in vec2 kzTextureCoordinate1; - Second texture coordinate set
  in vec4 kzColor0;             - Vertex color

Built-in uniform matrices:
  uniform mat4 kzProjectionCameraWorldMatrix; - Combined projection*view*model matrix (REQUIRED for gl_Position)
  uniform mat4 kzWorldMatrix;                 - Model-to-world matrix
  uniform mat4 kzNormalMatrix;                - Normal transformation matrix (inverse transpose of world)
  uniform vec4 kzViewPosition;                - Camera position (xyz) and type flag (w: 0=ortho, 1=perspective)

Minimum vertex shader pattern:
  void main()
  {
      gl_Position = kzProjectionCameraWorldMatrix * vec4(kzPosition, 1.0);
  }

FRAGMENT SHADER STRUCTURE
A Kanzi fragment shader computes the final pixel color.

Fragment output:
  out mediump vec4 outColor;    - Final fragment color (REQUIRED)

Minimum fragment shader pattern:
  void main()
  {
      outColor = vec4(1.0, 1.0, 1.0, 1.0);
  }

UNIFORMS
Uniforms declared in shaders become properties on the material type after sync.
Kanzi automatically maps uniform types to property types:
  uniform float MyFloat;           -> Float property
  uniform int MyInt;               -> Int property
  uniform bool MyBool;             -> Bool property
  uniform vec2 MyVec2;             -> Vector2D property
  uniform vec3 MyVec3;             -> Vector3D property
  uniform vec4 MyVec4;             -> Vector4D (or Color) property
  uniform mat4 MyMatrix;           -> Matrix4x4 property
  uniform sampler2D MyTexture;     -> Texture property
  uniform samplerCube MyCube;      -> Cubemap Texture property

Common uniform conventions:
  uniform mediump float BlendIntensity;   - Overall opacity multiplier (standard in Kanzi)
  uniform mediump vec4 Ambient;           - Ambient color
  uniform sampler2D Texture;              - Primary texture
  uniform vec2 TextureOffset;             - Texture UV offset
  uniform vec2 TextureTiling;             - Texture UV tiling (scale)

PASSING DATA BETWEEN VERTEX AND FRAGMENT SHADERS
Use 'out' in vertex shader and matching 'in' in fragment shader:
  // Vertex shader:
  out vec2 vTexCoord;
  out vec3 vNormal;
  out vec3 vWorldPosition;

  // Fragment shader:
  in vec2 vTexCoord;
  in vec3 vNormal;
  in vec3 vWorldPosition;

LIGHTING UNIFORMS (for lit shaders)
Kanzi provides light data when lights are in the scene:

Directional lights (when KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS > 0):
  uniform vec3 DirectionalLightDirection[KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS];
  uniform vec4 DirectionalLightColor[KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS];

Point lights (when KANZI_SHADER_NUM_POINT_LIGHTS > 0):
  uniform vec3 PointLightPosition[KANZI_SHADER_NUM_POINT_LIGHTS];
  uniform vec4 PointLightColor[KANZI_SHADER_NUM_POINT_LIGHTS];
  uniform vec3 PointLightAttenuation[KANZI_SHADER_NUM_POINT_LIGHTS];

Spot lights (when KANZI_SHADER_NUM_SPOT_LIGHTS > 0):
  uniform vec3 SpotLightPosition[KANZI_SHADER_NUM_SPOT_LIGHTS];
  uniform vec4 SpotLightColor[KANZI_SHADER_NUM_SPOT_LIGHTS];
  uniform vec3 SpotLightDirection[KANZI_SHADER_NUM_SPOT_LIGHTS];
  uniform vec3 SpotLightConeParameters[KANZI_SHADER_NUM_SPOT_LIGHTS];
  uniform vec3 SpotLightAttenuation[KANZI_SHADER_NUM_SPOT_LIGHTS];

PREPROCESSOR DEFINES (set by Kanzi engine at compile time)
  KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS - Number of directional lights
  KANZI_SHADER_NUM_POINT_LIGHTS       - Number of point lights
  KANZI_SHADER_NUM_SPOT_LIGHTS        - Number of spot lights
  KANZI_SHADER_SKINNING_BONE_COUNT    - Number of bones for skeletal animation
  KANZI_SHADER_MORPH_TARGET_COUNT     - Number of morph targets
  KANZI_SHADER_USE_BASECOLOR_TEXTURE  - Whether base color texture is enabled

EXAMPLE: Simple Color Shader (no texture, flat color)
Vertex:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  in vec3 kzPosition;
  uniform mat4 kzProjectionCameraWorldMatrix;
  void main()
  {
      gl_Position = kzProjectionCameraWorldMatrix * vec4(kzPosition, 1.0);
  }

Fragment:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  uniform mediump vec4 BaseColor;
  uniform mediump float BlendIntensity;
  out mediump vec4 outColor;
  void main()
  {
      outColor = vec4(BaseColor.rgb * BlendIntensity, BaseColor.a * BlendIntensity);
  }

EXAMPLE: Textured Shader (texture + color tint)
Vertex:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  in vec3 kzPosition;
  in vec2 kzTextureCoordinate0;
  uniform mat4 kzProjectionCameraWorldMatrix;
  uniform vec2 TextureOffset;
  uniform vec2 TextureTiling;
  out vec2 vTexCoord;
  void main()
  {
      vTexCoord = kzTextureCoordinate0 * TextureTiling + TextureOffset;
      gl_Position = kzProjectionCameraWorldMatrix * vec4(kzPosition, 1.0);
  }

Fragment:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  in vec2 vTexCoord;
  uniform sampler2D Texture;
  uniform mediump vec4 Ambient;
  uniform mediump float BlendIntensity;
  out mediump vec4 outColor;
  void main()
  {
      vec4 color = texture(Texture, vTexCoord);
      float alpha = Ambient.a * BlendIntensity;
      outColor.rgb = color.rgb * Ambient.rgb * alpha;
      outColor.a = color.a * alpha;
  }

EXAMPLE: Simple Lit Shader (diffuse lighting with one directional light)
Vertex:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  in vec3 kzPosition;
  in vec3 kzNormal;
  uniform mat4 kzProjectionCameraWorldMatrix;
  uniform mat4 kzWorldMatrix;
  uniform mat4 kzNormalMatrix;
  out vec3 vNormal;
  out vec3 vWorldPosition;
  void main()
  {
      vNormal = normalize(mat3(kzNormalMatrix) * kzNormal);
      vWorldPosition = (kzWorldMatrix * vec4(kzPosition, 1.0)).xyz;
      gl_Position = kzProjectionCameraWorldMatrix * vec4(kzPosition, 1.0);
  }

Fragment:
  #version 310 es
  precision highp float;
  precision highp int;
  precision mediump sampler2D;
  in vec3 vNormal;
  in vec3 vWorldPosition;
  uniform mediump vec4 BaseColor;
  uniform mediump float BlendIntensity;
  #if KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS
  uniform vec3 DirectionalLightDirection[KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS];
  uniform vec4 DirectionalLightColor[KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS];
  #endif
  out mediump vec4 outColor;
  void main()
  {
      vec3 normal = normalize(vNormal);
      vec3 color = BaseColor.rgb * 0.1;
      #if KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS
      for (int i = 0; i < KANZI_SHADER_NUM_DIRECTIONAL_LIGHTS; ++i)
      {
          vec3 L = normalize(-DirectionalLightDirection[i]);
          float NdotL = max(0.0, dot(normal, L));
          color += BaseColor.rgb * NdotL * DirectionalLightColor[i].rgb;
      }
      #endif
      outColor = vec4(color * BlendIntensity, BaseColor.a * BlendIntensity);
  }

BEST PRACTICES
- Always include BlendIntensity uniform to support opacity control.
- Use 'mediump' precision for color-related uniforms and varyings to save bandwidth.
- Name uniforms descriptively — they become material properties visible in the editor.
- Use TextureOffset and TextureTiling uniforms when working with textures for UV control.
- Keep shaders simple and focused. Complex effects can be composed via render passes.
- The fragment output must be premultiplied alpha: outColor.rgb = color.rgb * alpha.
- For 2D content, you typically only need kzPosition and kzTextureCoordinate0.
- For 3D content with lighting, also use kzNormal and the lighting uniforms.
- Ensure precision qualifiers match between shader stages — if the vertex shader declares
  'out mediump vec2 vTexCoord', the fragment shader must use 'in mediump vec2 vTexCoord'.
  Mismatched precisions cause link errors on some GPUs.
- For aspect ratio calculations, use the built-in GLSL function textureSize() when a
  texture is available, or the kzViewport uniform (kzViewport.z / kzViewport.w) when no
  applicable textures are present.
- Shadow maps must use sampler2DShadow instead of sampler2D. The GPU performs the depth
  comparison natively (often with free hardware-filtered results) and the call site is
  cleaner: use texture(shadowMap, vec3(shadowCoord.xy, refDepth)) instead of manual compare.
