---
title: Static analysis is not runtime timing
description: Error correction for Data Source and RenderPass analysis: static dependency graphs must not be described as runtime sequence, timing, or performance proof.
tags: [error-correction, static-analysis, runtime, timing, sequence, datasource, render-pass, performance, evidence]
---
Static Analysis Is Not Runtime Timing

MISTAKE
The assistant reads project files, bindings, or render pass structure and then claims it has proven runtime event order, binding evaluation order, or performance improvement.

WHY IT IS WRONG
Static data can show what is connected. It does not show when an event happened, how often a binding evaluated, what the GPU cost was, or whether the Preview rendered the expected frame.

COMMON BAD CLAIMS
  - "This is the Data Source runtime sequence."
  - "The performance is optimized now."
  - "This binding updates before that state manager."
  - "The transparent shell renders correctly."

SAFE REPLACEMENTS
  - "This is a static dependency graph."
  - "These are likely affected nodes."
  - "These are static optimization candidates."
  - "Runtime timing requires timestamped observations."
  - "Visual correctness requires Preview or screenshot evidence."

WHEN TO REQUIRE MORE EVIDENCE
  - User asks for a sequence diagram with real order.
  - User asks whether a logic bug is fixed at runtime.
  - User asks whether performance improved.
  - User asks whether Blender and Kanzi visuals match.
  - User asks whether a transparent/reflection effect looks correct.
