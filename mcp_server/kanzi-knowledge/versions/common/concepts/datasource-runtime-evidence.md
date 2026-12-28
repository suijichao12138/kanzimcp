---
title: Data Source runtime evidence boundary
description: Difference between static Data Source binding analysis and runtime update timing evidence in Kanzi projects.
tags: [datasource, data-source, datacontext, runtime, sequence, timing, binding, evidence, instrumentation]
---
Data Source Runtime Evidence Boundary

PURPOSE
Users often ask for a "Data Source sequence diagram" when they actually need to know which UI nodes change when data changes. Static binding analysis and runtime timing evidence answer different questions.

STATIC ANALYSIS CAN ANSWER
  - Which nodes or resources have bindings.
  - Which binding expressions mention DataContext, DataSource, or environment-style properties.
  - Which target properties are likely affected.
  - Which dependency edges can be inferred from binding expressions.
  - Which references are unresolved or ambiguous.

STATIC ANALYSIS CANNOT PROVE
  - Actual update order during Preview.
  - Whether a binding expression evaluated at a specific timestamp.
  - Whether a State Manager reacted before or after another node.
  - Whether an animation, trigger, or render pass side effect happened at runtime.
  - Real frame timing or performance cost.

RUNTIME EVIDENCE NEEDS
  - Timestamped source property observations.
  - Timestamped binding target observations.
  - State Manager state change observations.
  - Trigger/action execution observations when relevant.
  - Preview logs, Engine plugin logs, or Studio plugin instrumentation.

SAFE WORDING
Use "static dependency graph", "static impact candidates", or "likely affected nodes" unless runtime observations are present.

Do not use "runtime sequence", "proven update order", or "actual timing" without timestamped runtime evidence.

MERMAID GUIDANCE
If the user asks for a sequence diagram from static data, label the diagram clearly:

  Static Data Source dependency candidates, not runtime timing.

Then show source candidates on the left and affected nodes/properties on the right.
