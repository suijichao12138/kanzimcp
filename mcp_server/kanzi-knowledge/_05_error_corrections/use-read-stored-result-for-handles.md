---
title: Error — re-running tools instead of using read_stored_result on handles
description: When a tool result returns an offload handle, page into it with read_stored_result or search_stored_result rather than re-running the original tool.
tags: [error, tool-result, offload, handle, read-stored-result, search-stored-result]
source: [plugin]
kanzi_version: 4.1.0-alpha2
---
Use `read_stored_result` for Offload Handles

SYMPTOM
A tool returned a JSON envelope whose `meta.offloaded` is `true`:

  {
    "ok": true,
    "data": "42 bindings found",
    "error": null,
    "meta": {
      "offloaded": true,
      "handle": "result-abc123",
      "summary": "42 bindings found",
      "full_size_chars": 18724
    }
  }

Instead of using `meta.handle`, the assistant re-runs the original tool (e.g. `list_bindings` again on the same node) hoping for the full content, or asks the user for the information that was already collected.

CORRECTION
The handle is your access to the full result. Use one of two tools:

  read_stored_result(handle = "result-abc123", offset = 0, limit = 4000)
     Returns the full payload, paged. Default page size is 4000 characters, max 16000.

  search_stored_result(handle = "result-abc123", pattern = "FocusState")
     Case-insensitive substring search in the stored payload. Returns matching sections with surrounding context. Use when the payload is large and you only need specific information.

WHY OFFLOAD EXISTS
Some tools produce results larger than is efficient to put directly in the conversation (long binding lists, deep resource catalogues, big render pass trees). The plugin stores the full result server-side and gives you a handle plus a one-line summary. This keeps your working context small while preserving access to the complete data.

THE HANDLE IS STABLE FOR THE SESSION
  - Handles live as long as the Studio session.
  - They're cleared when the user clears the chat.
  - Re-running the original tool creates a new handle and a new copy of the data — wasteful.

PATTERN — SEARCH FIRST, READ IF YOU NEED MORE
If you're looking for specific information in a large result, `read_stored_result` is more efficient than paging through with `read_stored_result`. Only fall back to paged reads when you need a contiguous view of the data.

Example:
  User: "Which nodes have a Focus binding on them?"
  Tool: list_bindings (at project scope) returns 18KB + handle "result-xyz".
  You:  search_stored_result(handle = "result-xyz", pattern = "Focus")

EXAMPLE — THE WRONG WAY
  User: "List all the bindings on SpeedGauge."
  Tool: list_bindings(node_path = "...SpeedGauge") → offloaded envelope with handle.
  Wrong: Assistant says "OK, let me check those again" and re-calls list_bindings.
  Right: Assistant calls read_stored_result(handle = "...") or, if it wants specific ones, search_stored_result(handle = "...", pattern = "<something>").

SECOND-ORDER ERROR
Don't paraphrase the `summary` back to the user as if it were the full answer. The summary is a hint; it is not the data. If the user asks for specifics, read the handle.
