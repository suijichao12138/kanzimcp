---
title: Binding expression reference
description: Kanzi binding expression syntax — operators, built-in functions, path references, and examples.
tags: [binding, expression, propertybinding, expressionbinding, syntax, path, alias]
source: [docs]
kanzi_version: 4.1.0-alpha2
---
Kanzi Binding Expressions

PURPOSE
Reference for writing binding expressions when calling `create_binding` or `create_binding`. Use bindings to compute target property values from source properties, with optional arithmetic, comparison, or conditional logic.

BINDING TYPES
A binding is a single expression that evaluates to a value assigned to a target property. The two shapes are:

  PropertyBinding     — trivial pass-through: target <- {./SourcePath/Source.Property}
  ExpressionBinding   — target <- any valid expression (arithmetic, comparison, conditional, function call)

Both go through the same `create_binding` tool — the complexity of the expression is what differs.

EXPRESSION SYNTAX
Braces wrap references to property values or sub-expressions.
  { ... }         — reference wrapper
  .               — property access (Node.Property)
  #               — type reference
  ##              — render pass reference

OPERATORS
  Arithmetic      + - * / %
  Comparison      ==  !=  <  >  <=  >=
  Logical         &&  ||  !
  Conditional     cond ? thenValue : elseValue

BUILT-IN FUNCTIONS
  ceil(x), floor(x), round(x)
  min(a,b), max(a,b), abs(x), clamp(x, lo, hi), mod(a, b)
  pow(x, y), sqrt(x)
  sin(x), cos(x)            — radians
  CreateRotation(pitch, yaw, roll) — returns a 3D rotation vector (Euler angles, degrees, XYZ order).
    Use with property_field="ROTATION" on Node3D.RenderTransformation or Node3D.LayoutTransformation.
    pitch = rotation around X axis, yaw = rotation around Y axis, roll = rotation around Z axis.
    Example: CreateRotation(-6, 0, 0) tilts 6 degrees down (negative pitch = nose down).
    Example: CreateRotation(-CLAMP(-10, 30, b), -a, 0) clamps pitch between -10 and 30 degrees,
      uses -a as yaw (negated so positive scroll = clockwise), and 0 roll.

PATH FORMS
  ./NodeName/Node.Prop         — relative, starts at current node, descends to a child
  ../Sibling/Node.Prop         — relative, ascends one level
  /Absolute/Path/Node.Prop     — absolute from scene root
  {#AliasName/Node.Prop}       — reference a property through a node alias (alias uses '#', not '@')
  ##RenderPass/DrawObjects.X   — reference a property on a render pass

EXAMPLES

Simple property pass-through (scale child width to match parent):
  { ../Node2D.Width }

Scale by half:
  { ./Node2D.Width * 0.5 }

Conditional color flag:
  { ./IsActive ? 1.0 : 0.0 }

Min of two values:
  { min(./Node2D.Width, ./Node2D.Height) }

Descend into a named child's property:
  { ./Gauge/Gauge.CurrentValue }

Reference a render pass property:
  { ##MainRenderPass/DrawObjectsRenderPass.ViewPosition }

DEBUGGING
If a binding does nothing:
  1. Verify the source path resolves — use `list_properties(target_kind='node')` on the path's target to confirm the property exists.
  2. Verify the target property accepts the value type — a Color target won't accept a Float expression without conversion.
  3. Check for typos in property names (they are case-sensitive and require the type prefix, e.g. `Node2D.Width`, not `Width`).
  4. Use `list_bindings` on the target node to confirm the binding was created on the property you intended.
