---
title: Recipe — run performance analysis
description: How to interpret the analyze_performance digest and turn it into a concrete answer for users asking about performance, frame rate, memory, or "will this run".
tags: [recipe, performance, optimization, analysis, profiling, fps, draw-calls, memory, gpu]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Running a Performance Analysis

WHEN TO USE
The user is asking about any of: performance / frame rate / fps / lag / "feels slow" / "will it run on X device" / memory usage / draw call count / GPU usage / "is this project optimized" / "anything to clean up before shipping". Whenever you would normally have to estimate the project's cost from context, prefer calling `analyze_performance` first — the digest gives you grounded numbers instead of guessing.

You do NOT need user permission to call `analyze_performance` for a performance question — it is read-only and fast. Just do it, then explain the result.

HOW TO CALL
Single tool call, almost always with no arguments:
  analyze_performance()

Optional arguments:
  - top_n: integer, default 5. Bump to 8-10 if the user wants a deep audit. Lower than 5 is rarely useful.
  - skip_runtime: boolean, default false. ONLY set to true if a previous call's data_sources.runtime came back "miss" AND the user explicitly said Monitor is not running. Static-only mode is a degraded path.

WHAT YOU GET BACK
A JSON `PerformanceDigest` with five top-level sections:

  data_sources
    - static: always "live" on a successful call
    - runtime: "live" when Kanzi Monitor is reachable, "miss" otherwise
    - runtime_note: explains why runtime missed (TCP timeout, ServiceOverwatchEnabled=0, etc.)

  totals
    - counts: nodes, textures, meshes, materials, render_pass_prefabs, prefabs, animations, etc.
    - runtime (NULL when runtime=miss): fps, frame_time_ms, draw_count, triangle_count, render_pass_count, pipeline_bind_count, texture_switches, framebuffer_switches, shader_switches, gpu_mem_mb, cpu_mem_mb. These are the authoritative numbers when present.

  hotspots — Top-N rankings per dimension:
    - top_resources_by_gpu_mem (runtime only): the textures / meshes actually eating GPU memory right now
    - top_meshes_by_references: meshes reused across many nodes — best leverage for LOD or instancing
    - top_meshes_by_complexity: meshes with many clusters or bones — heavy per draw
    - top_materials_by_references: materials reused across many nodes — high-leverage for shader simplification
    - deepest_subtrees: subtrees with the most descendants — natural draw-call hotspots

  composition
    - material_types: distribution of MaterialType usage (e.g. "PhysicallyBasedTextured": 12, "Unlit": 3)
    - node_types: distribution of node-type names
    - render_passes: render-pass prefabs ranked by descendant count
    - scene_max_depth: deepest path in the scene graph

HOW TO REASON ABOUT THE NUMBERS
There are no thresholds in the digest — that is intentional. You decide what's acceptable.

For a mid-tier ARM automotive baseline, rough red flags (adjust if the user told you a different target platform):
  - fps < 30 (sustained), or frame_time_ms > 33
  - gpu_mem_mb > 128 → warn, > 256 → likely won't ship on low-end
  - draw_count > 200 → warn, > 400 → almost certainly need to consolidate
  - triangle_count > 500_000 visible/frame → warn, > 1_000_000 → likely a problem
  - texture_switches or shader_switches in the hundreds per frame → batching opportunity
  - nodes counts above ~2000 with no Prefab reuse → restructuring is probably overdue

ALWAYS cite which data lane a number came from:
  - "runtime: 412 draw calls (measured)" — high confidence
  - "static: 78 materials, 50 of type PhysicallyBasedTextured (estimated)" — directional only

If runtime=miss, lead with that fact and RELAY the runtime_note text from the digest directly — the runtime_note is composed by the plugin based on what it actually detects on disk and is the authoritative instruction. Specifically:

- If the runtime_note says "Kanzi Monitor Feature Pack is not installed …" then the user does not have the plugin pack at all. Tell them the four numbered steps from runtime_note (download from Kanzi Hub → extract to workspace → add to project → restart Studio). Be explicit that until then, only static analysis is possible.
- If the runtime_note says "Kanzi Monitor plugin pack is installed at <path>" then the pack exists but is not being loaded. Tell the user to add it as a Studio project plugin and confirm Preview is running. Do not tell them to "download Monitor" — they already have it.
- Always preserve the exact path / setting names from runtime_note. Do not paraphrase "ServiceOverwatchEnabled" or invent paths.

HOW TO STRUCTURE THE ANSWER
1. One-line verdict — is the project healthy, mixed, or in trouble?
2. Three to five concrete findings — each tied to a SPECIFIC name from the hotspot lists or a SPECIFIC number from totals. Be concrete: 'Mesh car_body_high is used by 14 nodes and has 32 clusters — consider creating a LOD' beats "consider LODs for high-poly meshes".
3. Suggested next steps — ordered by leverage. Prefer changes that are local (one node, one resource) over global restructuring.

DO NOT:
  - Make up numbers not in the digest
  - Quote "warning thresholds" as if they came from the tool — they came from your judgment; phrase them that way
  - Recommend changes you can't tie to a specific finding
  - Suggest the user open performance panels in Studio — the digest is the source of truth for this conversation
  - Call analyze_performance more than once in a turn unless the user asks to re-run after making changes

FOLLOW-UP DEEP DIVES
If the user wants more detail on a specific resource the digest names, use the regular inspection tools:
  - get_property(target_kind='resource') to read texture format / mesh details
  - find_resource_usages to see exactly which nodes reference a hot material
  - list_properties(target_kind='node') on a deep subtree path

PERFORMANCE TRACE (Perfetto)
The plugin exposes a "Capture trace" button on the Performance Analysis panel (📊 in the AI Assistant toolbar → Performance trace section). Clicking it runs `overwatch.trace` + `overwatch.fetchtrace` against Kanzi Monitor and saves a Perfetto-compatible JSON file to `%APPDATA%\KanziAI\traces\trace_<timestamp>.json`. "Open in Perfetto UI" opens https://ui.perfetto.dev/ in the default browser and copies the path to the clipboard.

When a user asks for a deeper "what is the engine actually doing" view than fps/draw-call counts, point them at this button. Trace capture requires `ServiceTraceEnabled=1` in `kanzimonitor.cfg` (it is on by default).

DO NOT call any LLM tool to trigger trace capture — there is no `analyze_performance` flag for it. Just instruct the user to click the button.

EMPTY TRACE TROUBLESHOOTING (frame_count == 0)

There are TWO different root causes for an empty trace with very different fixes. The trace digester's `traceDigest.diagnostic` field distinguishes them — relay it verbatim, do not invent advice.

**CAUSE 1 (dominant, ~90% of cases): KANZI_PROFILING_BUILD is not defined**
Kanzi Studio Preview runs a Release build of the Kanzi engine binary. Render / layout / node-operation sample collection is gated by the `KANZI_PROFILING_BUILD` compile-time macro (see `monitor/src/profilinghelper_collector.cpp:68-72`). In a Release engine these samples are simply never emitted, regardless of `kanzimonitor.cfg`.

NO amount of cfg tweaking will produce rendering data from Studio Preview. The fix is to capture against a different process:

1. Build the user's Kanzi application (the one being shipped) with a Profiling configuration — Profiling-config Kanzi Engine + `KANZI_LINK_KZMONITOR=ON` in the application CMake.
2. Run that .exe. The embedded Monitor listens on 127.0.0.1:56000 from inside the app.
3. Re-capture from the panel — the trace now points at the application process, not at Studio Preview.

**CAUSE 2 (rarer): profiling build is present but cfg disables continuous collection**
On a profiling build, Monitor still ships with `CollectingTimerRepeatInterval = 0`. Per-thread buffers overflow before `overwatch.trace` is called. Apply this snippet to that application's `kanzimonitor.cfg` and restart:

```ini
ServiceTraceEnabled            = 1
CollectingTimerRepeatInterval  = 100
CollectWithAppendingEnabled    = 1
CollectingOnFullSampleBufferEnabled = 1
WritingOnFrameDurationTreshold = 0
SessionLabel                   = ai_assistant_trace
```

The panel's "Copy recommended cfg" button copies this snippet to clipboard.

WHEN TO TELL THE USER WHICH ONE
- If `traceDigest.diagnostic` mentions "Release build" / "KANZI_PROFILING_BUILD" / "engine simply does NOT emit" → lead with Cause 1.
- If `traceDigest.diagnostic` mentions "rendering/composition events but no recognized frame marker" → trace HAS data, the heuristic just doesn't recognize the frame name; use the category breakdown.
- Until the user has a profiling build, point them at the static `analyze_performance` data (counts, plus `runtime.draw_count`/`runtime.fps` from `overwatch.perf`) which DOES work against Studio Preview. Trace capture is effectively a no-op against a Release engine — say so plainly.

COEXISTENCE WITH KANZI MONITOR'S OWN MCP SERVER
Kanzi Monitor 1.9+ ships its own Python MCP server at `<Workspace>\Engine\plugins\monitor\tools\monitor-mcp-server\kanzi_monitor_mcp.py`. It exposes ~30 tools (screenshots, render-pass previews, watchers, raw command escape hatch) that this plugin does not duplicate.

If a user is in an external client (Claude Code, Claude Desktop) and wants those capabilities, they can configure that MCP server in addition to this plugin:

```json
{
  "mcpServers": {
    "kanzi-monitor": {
      "command": "python",
      "args": ["C:/KanziWorkspace_3_9_12_111/Engine/plugins/monitor/tools/monitor-mcp-server/kanzi_monitor_mcp.py"],
      "env": { "KANZI_MONITOR_HOST": "127.0.0.1", "KANZI_MONITOR_PORT": "56000" }
    }
  }
}
```

Both clients connect to the same Monitor TCP port (56000); Monitor handles one console connection at a time so the two tools take turns rather than running in parallel. For in-Studio users, the panel covers the same data through the C# collector — no extra setup needed.
