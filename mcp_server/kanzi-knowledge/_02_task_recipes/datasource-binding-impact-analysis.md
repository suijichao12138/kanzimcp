---
title: Recipe — analyze Data Source binding impact
description: Static workflow for finding nodes affected by Data Source, DataContext, and binding expressions before explaining impact to the user.
tags: [recipe, datasource, data-source, datacontext, binding, impact, sequence, analysis, affected-nodes]
---
Data Source Binding Impact Analysis

WHEN TO USE
Use this when the user asks which nodes are affected by Data Source or DataContext values, asks for a binding impact report, or asks for a Data Source sequence diagram.

CORE RULE
Treat this as static project analysis unless a runtime trace is available. Static binding structure can identify likely affected nodes and dependency edges, but it cannot prove the real order in which values update at runtime.

WORKFLOW
  1. Inspect the current project context for likely DataContext owners and bound nodes.
  2. List bindings on the relevant nodes, prefabs, and binding-capable resources.
  3. Classify expressions that mention DataContext, DataSource, EffectiveDataContext, EffectiveActivitySource, or known environment-style properties as data-driven candidates.
  4. Build a static graph:
        Data source or context path -> binding expression -> target item property
  5. Return affected nodes, target properties, binding expressions, and unresolved references.
  6. If the user asked for a sequence diagram, label it "static dependency diagram" unless runtime observations are present.

WHAT TO REPORT
  - Total bindings inspected.
  - Data-driven binding candidates.
  - Affected node paths and target properties.
  - DataContext or DataSource paths mentioned by expressions.
  - Warnings for unresolved paths.
  - A limitation statement that runtime timing is not proven.

WHAT NOT TO CLAIM
Do not say "this is the runtime update order" unless the assistant has runtime observations from Preview logs, an Engine plugin, or a Studio plugin probe.

FOLLOW-UP
If the user needs the real update sequence, propose runtime instrumentation: collect timestamped observations for source property changes, binding target changes, State Manager reactions, and visible side effects.
