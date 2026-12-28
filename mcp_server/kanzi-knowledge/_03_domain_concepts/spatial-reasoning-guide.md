---
title: Spatial reasoning and camera framing
description: How to interpret and adjust 3D transforms, cameras, and framing in Kanzi without reading bounding boxes.
tags: [3d, transformation, camera, spatial, framing, fov, layout]
source: [curated, docs]
kanzi_version: 4.1.0-alpha2
---
Spatial Reasoning for 3D Scenes

PURPOSE
The plugin has no general 3D geometry introspection tool — you cannot read bounding boxes, compute world-space positions, or derive model scale from the scene graph. When a user asks to "frame the car properly" or "move the camera closer", the workflow is: **reason about the transform, change it, ask the user to check the preview, iterate**.

TRANSFORMATION FORMAT
`Node3D.LayoutTransformation` holds scale, rotation, and translation. The rotation is Euler angles in degrees, rotation order XYZ. The translation is in Kanzi world units (conventionally metres).

When you set this property, use one of these accepted formats:
- JSON object: `{"scaleX":1,"scaleY":1,"scaleZ":1,"rotationX":0,"rotationY":90,"rotationZ":0,"translationX":0,"translationY":0,"translationZ":0}` — all keys optional, omitted ones preserve current values or default to identity.
- Named string: `"Scale=1,1,1; Rotation=0,90,0; Translation=0,0,0"` — each component optional, omitted ones preserve current values or default to identity.
- Function string: `"Srt3D(1,1,1,0,90,0,0,0,0)"` — all nine values required.

TRANSFORM APPLICATION ORDER
Kanzi applies transforms in the order: scale → rotation → translation within the node's local space, and each node's transform composes with its parent's.

"Changing the rotation on the camera has no visible effect" almost always means the camera is a child of a parent that is itself rotated, so the camera's local rotation is fighting against an inherited one. Check the parent chain first (`get_property(target_kind='node')` on parent nodes) before adjusting the camera.

"TOWARDS" AND "AWAY" ALONG THE VIEW AXIS
The common convention is cameras look along -Z in their local space — so translating the camera in +Z moves it **backward** away from the subject. This is only a convention; projects set up with a rotated parent or a different up-axis may invert it. Confirm the direction by asking the user whether the first small change made the subject larger or smaller, then adjust signs for the subsequent iterations.

CAMERA STARTING VALUES
Good first guesses for common HMI/demo framings:

  Full-car 3/4 view       Camera.Fov 45-60, position (3, 1.5, -6), rotation (0, -25, 0)
  Front view              Camera.Fov 50, position (0, 1.2, -8), rotation (0, 0, 0)
  Side view               Camera.Fov 50, position (8, 1.5, 0), rotation (0, -90, 0)
  Top-down                Camera.Fov 60, position (0, 6, -4), rotation (-45, 0, 0)
  Instrument cluster      Camera.Fov 30-40, position (0, 0.8, -1.5), rotation (-10, 0, 0)
  Generic default         Camera.Fov 60, position (0, 2, -5), rotation (-15, 0, 0)

If the model came from Blender or another DCC, the import may have re-scaled the model by an order of magnitude. If the starting framing is unusably far off, ask the user whether the model root has a non-unit scale (`get_property(target_kind='node')` on the model root) before moving the camera again — scaling the model root is usually cleaner than chasing the camera.

VISUAL SYMPTOM → ADJUSTMENT
Treat the preview as the source of truth. Small iterative changes beat large corrections.

  Subject too small        camera too far     reduce |Z| or reduce Fov
  Subject fills frame      camera too close   increase |Z| or increase Fov
  Subject off-centre       camera offset      adjust X or Y translation
  See only the top         camera too high    lower Y translation
  See only the bottom      camera too low     raise Y translation
  Black or empty frame     pointing wrong way reset to a known-good value from the table above and iterate
  Image looks distorted    extreme Fov        bring Fov back into 45-60 range

Small steps: 0.3-1.0 units for translation, 3-10 degrees for rotation, 5-15 degrees for Fov. Change one or two parameters per iteration, not all of them.

PARENT-TRANSFORM PITFALL
If you see "I keep changing the camera but the frame doesn't move", check whether the camera is nested under an Empty Node 3D with its own rotation/scale. Adjust the parent's transform, or move the camera to a parent with an identity transform.

HDRI / ENVIRONMENT ROTATION
Rotating the Scene or the scene root affects the environment map visually, not just the meshes. If only the HDRI appears wrong (sky in the wrong direction), that is controlled by the environment rotation, not the camera.

READING TRANSFORMS BACK
`get_property(target_kind='node')` may return null for `Node3D.LayoutTransformation` even after a successful set. Do not use this as evidence the set failed. If you need confirmation, the user can observe the preview, or you can ask them to report the transform value from Studio's property panel.
