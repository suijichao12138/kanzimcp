---
title: Release notes
description: Here you can find the release notes for Kanzi Monitor.
tags: [monitor, plugin, monitor]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Release notes

Here you can find the release notes for Kanzi Monitor.

## 1.9.2

Compatible with Kanzi 3.9.4 through 3.9.15.

### New features

#### Overlay controls in the Monitor Web UI and MCP server

* The Monitor Web UI Screen tab adds an ****Overlay Controls**** section for driving the on-screen overlays without the raw console: PerformanceInfo level, Monitor UI visibility, BasicUI screen selection, and font scale.
* The MCP server adds `get_ui_visibility`, `get_basicui_screens`, `set_basicui_screen`, `get_font_scale`, and `set_font_scale`, and extends `toggle_ui` with an optional `node_tree` parameter (KZMON-450).

#### SuspendWhenIdle control in the Monitor Web UI and MCP server

* The Monitor Web UI Performance tab adds a SuspendWhenIdle status indicator and toggle, and the MCP server adds `get_idle_suspend` and `set_idle_suspend` (KZMON-449).

#### Cubemap and texture-type resource inspection

* `resinfo` and `overwatch.resourceinfo` now report each texture’s type, face count, slice count, and cubemap flag.
* The Monitor Web UI Resource Viewer shows the texture type and per-face cubemap previews, and `overwatch.texturepreview` (with the MCP `get_texture_preview` tool) accepts a `face` argument to preview an individual cubemap face (KZMON-444).

#### View in Perfetto from the Monitor Web UI

* The Monitor Web UI Trace tab adds a ****View in Perfetto**** action that opens a captured or fetched trace directly in the Perfetto UI (KZMON-445).

#### Composition-target render pass in the example application

* The example scene now includes a composition-target render pass, so the Overwatch render-pass tools (`overwatch.renderpasses`, `overwatch.framebuffers`, `overwatch.renderpasspreview` and their MCP equivalents) have real composition targets to inspect out of the box (KZMON-427).

#### Offline HTML documentation in every package

* Offline HTML documentation now ships in every platform package, not only the Windows package (KZMON-395).

### Changes

#### Default image orientation for previews

* Image previews now match the screen orientation by default in the Monitor Web UI and the MCP image tools (`take_screenshot`, `get_texture_preview`, `get_render_pass_preview`). In the Web UI, the ****Flip vertical**** checkbox toggles the raw orientation (KZMON-448).

#### Windows package: Visual Studio 2019 libraries only

* The Windows package now bundles prebuilt Visual Studio 2019 (vs2019) support libraries only; the prebuilt vs2015/2017 libraries are no longer included. vs2017 remains buildable from the bundled source. See [Migration guides](migration-guide.html) for the build steps and integration options (KZMON-431).

#### Minimized Android debug builds by default

* Android debug builds of the plugin now minimize debugging information by default when building from source (the delivered prebuilt binaries were already minimized); pass `-PminimizeDebug=false` to restore full debug symbols. See [Integrating Kanzi Monitor from source code](../integration-source-code.html) (KZMON-452).

### Notable fixes

* Fixed node-property JSON being rejected by the Monitor Web UI when a property held a non-finite float (for example an infinite layout value); non-finite floats are now serialized as `null` in Overwatch JSON output (KZMON-440).
* Fixed the misspelled trace configuration key `WritingOnFrameDurationTreshold`; the corrected `WritingOnFrameDurationThreshold` is now documented, and the old spelling is kept as a deprecated alias (KZMON-453).
* Fixed profiling traces being rejected by the Perfetto trace viewer (`trace_sorter_negative_timestamp_dropped`) on some platforms and uptimes; Kanzi Monitor now emits session-relative timestamps, so every trace starts at 0 and loads correctly (KZMON-265).
* Fixed sub-microsecond profiling scopes rendering as zero-duration events in the trace viewer; trace `ts` and `dur` are now emitted as fractional microseconds (KZMON-411).
* Fixed the Monitor Web UI “Connected” status indicator staying green after the Kanzi application exits; it now reflects the live bridge-to-Monitor link state (KZMON-135).
* Fixed RemoteConsole failing to rebind port 56000 after the previous app instance exited, which had broken reconnect from the Web UI, RemoteConsoleClient, and MCP server (KZMON-135).
* Fixed the prebuilt Windows tool binaries (`monitor-web-ui.exe`, `RemoteConsoleClient`, `SerialConsoleClient`) being flagged by Windows Defender / SmartScreen; they are now Authenticode code-signed with the Rightware certificate (KZMON-447).
* Clarified the CMake integration documentation: `target_link_libraries` must appear after the `add_executable` call that defines the target, preventing a “Cannot specify link libraries for target … which is not built by this project” error. See [Integrating Kanzi Monitor from source code](../integration-source-code.html) (KZMON-446).
* Fixed incorrect console configuration key names in the tool READMEs and MCP server documentation; the documented keys are now `RemoteConsoleEnabled`, `SerialConsoleEnabled`, and `RemoteConsolePort` (KZMON-342).
* The Monitor Web UI screenshot-timeout message now suggests enabling **Allow preview to update if not in focus** when capturing in Kanzi Studio Preview, where the render stage otherwise never completes (KZMON-443).
* Fixed the `quit` and `appquit` commands falsely reporting `executed successfully` on Android, where the platform owns the process lifecycle and they cannot terminate the application; they now take no action on Android and report that they are not supported (KZMON-480).

## 1.9.1

Compatible with Kanzi 3.9.4 through 3.9.15.

### New features

#### Extended Kanzi version compatibility

* Kanzi Monitor now supports Kanzi 3.9.4 through 3.9.15, extending the minimum supported version from 3.9.8 to 3.9.4.
* All version-dependent features are automatically version-guarded. On older Kanzi versions, some features are gracefully disabled:

 * ****Kanzi < 3.9.6****: Auto-focus for the on-screen UI overlay is not available. The overlay UI is fully functional without it.
 * ****Kanzi < 3.9.8****: FPS measurement uses the `Application::getFramesPerSecond()` fallback instead of the `FrameTimeQueue`-based calculation.
 * ****Kanzi < 3.9.10****: `overwatch.allresources` is not available (requires `getAllResources()` API). Resource details (`overwatch.resourceinfo`), texture preview, framebuffers, and render pass commands work on all versions using the loaded-resources fallback.
 * ****Kanzi < 3.9.13****: Glyph cache generation counter is not available in font inspection.

#### Font and glyph cache inspection

* The `fontinfo` command shows all active FontRuntime instances with font identity (family, file), style definition (size, style, weight, layout, rendering), glyph cache state (texture dimensions, GPU memory, generation), and which nodes use each font.
* The Overwatch service exposes font data through two new commands:

 * `overwatch.fonts` returns all active FontRuntimes as JSON with style, glyph cache, metrics, and node info.
 * `overwatch.glyphcachepreview` returns a base64-encoded RGBA preview of a glyph cache texture.
* The Monitor Web UI adds a ****Fonts**** tab for browsing active fonts, viewing font identity and style details, font metrics (line height, ascender, descender), glyph cache memory, and live glyph atlas texture preview.
* The MCP server adds `get_fonts` and `get_font_glyph_cache_preview` tools for AI-assisted font inspection.
* When the node tree is not available, all font inspection interfaces show an informational message instead of empty results.

#### Runtime glyph cache size control

* `overwatch.setglyphcachesize <width> <height>` sets the glyph cache texture size for newly created caches at runtime, enabling glyph cache pressure testing without recompiling the application.
* The command is gated behind the `OverwatchPropertyChangeEnabled` configuration flag. A warning is logged when the cache size is set below 128x128.
* `overwatch.fonts` includes a `configuredGlyphCacheSize` field when the size has been overridden, and a `uniqueCacheCount` field showing the number of distinct glyph cache textures. GPU memory totals are deduplicated when multiple fonts share the same cache.
* The Monitor Web UI Fonts tab shows the current glyph cache size as editable inputs, with visual feedback on change.
* The MCP server adds a `set_glyph_cache_size` tool.

#### Graphics API call logging

* The `graphicslog` command toggles graphics API call logging at runtime. Usage: `graphicslog [0|1] [dump]`. When enabled, all OpenGL API calls are logged to the application’s registered loggers (console, file sinks, LogService).
* The optional `dump` parameter enables full GL state dumps on every draw call, showing framebuffer state, viewport, vertex attributes, shader program details (active attributes, uniforms with current values), and texture bindings.
* The Overwatch service adds `overwatch.graphicslog` with frame-count limiting: `overwatch.graphicslog 1 dump 5` captures 5 frames of GL calls with state dumps, then auto-disables.
* The Monitor Web UI Logs tab includes graphics logging controls with an on/off toggle, state dump checkbox, and optional frame count.
* The MCP server adds `set_graphics_logging` and `get_graphics_logging` tools.
* Frame boundary markers (`--- RenderStage entered: Frame N ---`) are automatically injected into the log stream when graphics logging is active, making it easy to identify per-frame GL call sequences.
* Includes a workaround for a Kanzi engine bug where GL state dump only works when the internal vendor is set to Chromium.

#### Build configuration and diagnostics reporting

* The `kzinfo` command now reports the build configuration (Debug, Profiling, or Release) and whether the graphics logging backend is available.
* The `overwatch.status` JSON response includes `buildConfig` and `graphicsLogAvailable` fields for programmatic access. The Monitor Web UI uses these to surface build context.

#### Log category filtering

* The Monitor Web UI Logs tab adds a category filter dropdown to show or hide log entries by category (e.g. `generic`, `debug`). Filters apply to both the on-screen display and the downloaded .txt file.

#### Configurable log buffer size

* `overwatch.logconfig` queries or sets the in-memory log buffer size at runtime. Usage: `overwatch.logconfig maxentries <count>`. The default size is 100 entries.
* The MCP server adds `set_log_buffer_size` and `get_log_config` tools for programmatic access.

#### Example application: glyph cache stress testing

* The example application `CustomPerformanceTools` plugin includes a `glyphcachestress` command that cycles mixed Latin and CJK text through all `TextBlock` nodes in the scene to provoke glyph cache flush conditions.
* Usage: `glyphcachestress [interval_ms] [node_filter]`. Use `glyphcachestress stop` to restore original text and show a summary.
* The command requires `OverwatchPropertyChangeEnabled = 1` and a CJK-capable font for full effect. It works on Kanzi 3.9.4 and later.
* This command demonstrates how to implement custom diagnostic commands using the Kanzi Monitor Command Processor service API.

### Notable fixes

* Fixed Web UI Resources tab stuck on “Loading details…” and corresponding MCP tools timing out on Kanzi versions before 3.9.10. Resource details (`overwatch.resourceinfo`), texture preview (`overwatch.texturepreview`), framebuffer list (`overwatch.framebuffers`), render pass tree (`overwatch.renderpasses`), and render pass preview (`overwatch.renderpasspreview`) now work on all supported Kanzi versions.
* Fixed RemoteConsole crash on Android and embedded platforms caused by a shared `SocketStreamBuf` race condition. The input reading thread (recv) and main thread (send) shared the same internal buffer pointers with no synchronization. Split into separate `SocketReadBuf` and `SocketWriteBuf` with independent buffers. Backported from 1.40.0 (KZMON-232).
* Fixed CMake platform packages (QNX, Linux) missing tools directory. Packages now include the full tools tree: RemoteConsoleClient and SerialConsoleClient (source + prebuilt binaries), Monitor Web UI (source + standalone executable), and MCP server.

## 1.9.0

Initial release of Kanzi Monitor for Kanzi 3.9. Compatible with Kanzi 3.9.8 through 3.9.15.
A source-only distribution package is available for building the plugin from source against any supported Kanzi 3.9.x version.

### Features

#### Command Processor Service

* Local console for interactive command-line access over stdin/stdout.
* Remote console for command access over TCP sockets.
* Serial console for command access over serial ports (UART). Supports Windows COM ports and POSIX serial devices.
* Built-in commands for application control, scene graph inspection, and diagnostics.
* Support for custom application-defined commands.

#### Trace Service

* Profiling data collection with configurable sample buffers and collection intervals.
* JSON trace export compatible with the Perfetto trace viewer.
* Configurable automatic trace output on exit, on timer, or when frame duration exceeds a threshold.

#### UI Service

* On-screen overlay with basic, report, and control screen modes.
* Configurable font scaling for high-DPI devices.
* Touch and key input support.

#### Log Service

* In-memory log buffer with on-screen presentation.
* Console access to log entries.
* KanziLog trace pipeline diagnostics for troubleshooting missing log entries.

#### Performance Service

* Runtime performance statistics and counters with PerformanceInfo profiling category.
* Performance metric watchers that trigger commands when thresholds are crossed.

#### Overwatch Service

* JSON-based remote introspection of the scene graph, resources, rendering, data sources, and performance.
* Scene graph browsing with configurable depth limiting.
* Property querying and modification for any node in the scene graph.
* Resource inspection with CPU/GPU memory usage and detailed metadata.
* Texture preview and render pass output preview.
* Screenshot capture with scheduled framebuffer readback.
* Real-time performance metrics including FPS, frame times, and render statistics.
* DataSource inspection including `DataObjectList` nodes with item data.
* Log entry access and trace profiling control.
* Graphics backend information including GPU vendor, renderer, and extension list.

### Tools

* ****Monitor Web UI**** — browser-based GUI for remote inspection and debugging of Kanzi applications. Connects over TCP or serial and offers live scene graph browsing, property editing, resource and texture preview, screen capture, render pass visualization, performance monitoring, and trace capture. All platform packages include a prebuilt standalone executable.
* ****MCP Server**** — Model Context Protocol server that enables AI assistants such as Claude Code and Claude Desktop to inspect and control a running Kanzi application. Connects over TCP or serial and exposes all Overwatch commands as structured tools.
* ****RemoteConsoleClient**** — command-line TCP client for the remote console. Prebuilt for Windows and Linux.
* ****SerialConsoleClient**** — command-line serial client for the serial console. Prebuilt for Windows and Linux.

### Platform support

* Windows (MSVC 2017/2019)
* Android (NDK + AAR)
* QNX (700/710)
* Linux

### See also

[Migration guides](migration-guide.html)

[Known issues](known-issues.html)
