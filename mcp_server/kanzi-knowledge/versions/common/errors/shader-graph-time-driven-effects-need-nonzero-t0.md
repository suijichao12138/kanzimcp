---
title: Error — time-driven shader graph effects appear dead at t=0
description: Studio Preview starts at t=0 the first frame. Math chains whose `builtin.time`-derived value evaluates to 0 there (`sin(t)`, `abs(sin(t))`, `t * speed`) produce a 0 contribution to emissive or UV offset, which often reads as a black or static surface. Author so the t=0 state is visually meaningful — bias pulses around a non-zero midpoint, add a constant phase offset, lerp from baseline to peak. Authoring discipline, not a runtime bug.
tags: [error, shader-graph, time, animation, preview, t-zero, pulse]
source: [curated]
kanzi_version: 4.1.0-alpha2
ignore_refs: [time, sin, abs, lerp, t, baseline_color, peak_color, freq, kzTime, kzDeltaTime, uniforms]
---
Time-driven graphs need a meaningful t=0 state

SYMPTOM
A `builtin.time`-driven shader graph appears static or dead-black the moment the user opens Studio Preview, then springs to life a moment later. Or, more confusing, never springs to life at all because the t=0 value is wired into a multiply that zeroes the rest of the chain.

Examples:
- A pulse `abs(sin(t * freq))` evaluates to **0** at t=0 → emissive contribution is zero → surface is pure black until t crosses the first quarter-period.
- A UV scroll `uv + t * speed` evaluates to `uv + 0` at t=0 → texture renders at its default offset. Reads as static until t advances.
- A time-rotated mask `rotate(uv, t * angularSpeed)` evaluates to no rotation → mask sits at the unrotated baseline.

If the t=0 evaluation also happens to be a fixed point of the underlying function (zero of sin, zero of mod, etc.), the surface is dead — not just unanimated, but visually broken.

ROOT CAUSE
`builtin.time` reads the Kanzi engine's `kzTime` fixed uniform, which is the number of seconds since shader bind. The engine starts that counter at 0 when the material first compiles in Preview. The first frame after that, `kzTime ≈ 0`. So any math chain that has `0` as an absorbing element (multiply by 0, exponent of 0 on a base that gives 0 result, etc.) collapses to zero at t=0.

This isn't a bug — it's how time works. But the failure mode is silent and looks identical to "the AI authored a broken graph."

CORRECTION — author so t=0 reads visually
Bias the math chain so the t=0 evaluation produces a value the user can see immediately.

| Chain | Value at t=0 |
|---|---|
| `sin(t * freq)` | 0 ❌ |
| `abs(sin(t * freq))` | 0 ❌ |
| `t * speed` | 0 ❌ |
| `cos(t * freq)` | 1 ✅ (non-zero — usable as-is) |
| `0.5 + 0.5 * sin(t * freq)` | 0.5 ✅ (biased — usable) |

Authoring guidance:
- **For 0..1 pulses:** use `0.5 + 0.5 * sin(t * freq)` instead of `abs(sin(t * freq))`. Single-frequency, value 0.5 at t=0 (mid-brightness). Costs one extra `math.multiply` and one `math.add` over the abs form; the gain is the surface reads visibly the moment Preview starts.
- **For UV scroll:** the t=0 offset is (0, 0), which is fine — the texture renders at default UVs and starts scrolling once Preview advances. Tell the user "the graph is correct; Preview will scroll it from this starting position."
- **For rotations or colour cycles:** add a constant phase offset so the t=0 evaluation isn't at the fixed point of the cycle.
- **For amplitudes that need an always-on baseline:** lerp from `baseline_color` to `peak_color` using the pulse value as alpha — the surface still glows at the trough of the cycle.

WHY THIS MATTERS MORE THAN IT SOUNDS
The "dead at t=0" failure looks identical to "the AI authored a broken graph" — the user sees a black surface, no error message, no indication that the math chain just needs a non-zero baseline. When you generate any time-driven graph, lead with: "Studio Preview must be running to see the animation. The chain is biased around a non-zero midpoint so the surface reads visibly the first frame — at t=0 the pulse is at half brightness, not pure black."

VERIFICATION
- Open the graph in Studio. Apply the material to a 3D mesh. Run Preview.
- The surface should read visibly the first frame (not pure black) AND animate while Preview is playing.
- If it reads at t=0 but doesn't animate as Preview advances, the time uniform isn't ticking — check that the Studio build includes the `kzTime` codegen fix (EDITORS-943, fixed 2026-05-25). Earlier dev builds shipped with a codegen that emitted the wrong uniform name and produced static surfaces regardless of Preview state.
- If it animates but reads as pure black at t=0, the chain needs a non-zero-baseline bias.
- If neither, re-check the chain against `shader-graph-node-types` for type-correctness and `shader-graph-authoring-limits` for unsupported intent (light-direction-dependent shading, normal perturbation, etc.).

HISTORICAL — codegen bug fixed in EDITORS-943
Earlier dev builds of Kanzi 4.1.0-alpha2 had a Material Editor codegen bug: the assembled fragment shader emitted `struct Uniforms { vec2 time; }; uniform Uniforms uniforms;` and `BlockTime` read `uniforms.time.x` / `.y`. The Kanzi engine binds time to a uniform named `kzTime`, not `uniforms` — so the time field was never written, and every time-driven shader graph effect sat frozen at zero regardless of Preview state. Fixed in [EDITORS-943](https://rightware.atlassian.net/browse/EDITORS-943) (web-plugins repo): the codegen now emits `uniform mediump float kzTime;` directly, `BlockTime` reads `kzTime`, and the `builtin.time.out_1` (delta-seconds) port was dropped (Kanzi has no `kzDeltaTime` binding). After the fix, time-driven graphs animate normally.

If a user reports static behaviour on a development build, ask whether their Studio includes the EDITORS-943 fix; rebuilding `web-plugins` and reloading Studio usually unblocks them.

RELATED
- `shader-graph-emissive-glow` (pulse mode depends on `builtin.time`)
- `shader-graph-uv-scroll-texture` (animation depends on `builtin.time`)
