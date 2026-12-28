---
title: Release acceptance gates for Kanzi Agent work
description: Evidence gates for complex Kanzi work: readbacks, diagnostics, Preview checks, visual verdicts, and honest limitations.
tags: [best-practice, acceptance, validation, release, evidence, readback, preview, report, visual, performance]
---
Release Acceptance Gates for Kanzi Agent Work

PURPOSE
Complex Kanzi work should finish with evidence, not only a tool success message. Use this checklist for vehicle replacement, render pass changes, Data Source analysis, shader/material changes, and feature workflows.

TIERS
  Tier 1: Tool success
    The tool returned success. This is necessary but not enough.

  Tier 2: Readback
    Read the changed property, binding, trigger, state transition, material, or render pass reference back from Studio.

  Tier 3: Structural diagnostic
    Use a project, binding, vehicle contract, or render pass diagnostic report when the task spans multiple project items.

  Tier 4: Preview or runtime evidence
    Required for visual correctness, animation behavior, runtime Data Source timing, and performance claims.

  Tier 5: Final report
    For release-level work, summarize inputs, changes, evidence, known limitations, and remaining manual checks.

TASK-SPECIFIC GATES
  Vehicle door or light
    Verify property, trigger, state manager or material readback. Preview is needed for visual/animation confirmation.

  Data Source impact
    Static report is enough for affected-node candidates. Runtime sequence needs timestamped observations.

  RenderPass performance
    Static route graph is enough for candidates. Performance improvement needs timing evidence.

  Blender-to-Kanzi visual replacement
    Verify input consistency, project structure, material/readback, and Preview comparison.

REPORT HONESTLY
If evidence is missing, say what is verified and what is not. Do not turn a partial structural check into a completed visual or runtime claim.
