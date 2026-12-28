---
title: Known issues
description: [Release notes](release-notes.html)
tags: [monitor, plugin, monitor]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Known issues

* Kanzi Monitor disables the local console of the Command Processor when running in Kanzi Studio Preview. You can use the remote console in Kanzi Studio Preview.
* Kanzi can load plugins from dynamic libraries in an unpredictable order. If other plugins depend on Kanzi Monitor during their initialization, explicitly load Kanzi Monitor from the application during startup. This lets the application make sure that the Kanzi Monitor plugin loads first.
* When you enable the remote console, Kanzi Monitor attempts to open a remote console and bind to a socket port. This can fail if another application or another Kanzi Monitor instance already uses that port. To resolve this issue, choose a different port number, or avoid running another Kanzi Monitor instance with the remote console enabled at the same time.
* When you enable the serial console, Kanzi Monitor attempts to open the configured serial port. This can fail if the port does not exist, another application uses it, or it requires elevated privileges. On Windows, virtual COM port drivers (such as com0com) can require test-signed driver mode.
* When you capture a screenshot or framebuffer preview while the application runs in Kanzi Studio Preview, the capture can time out. Kanzi Studio Preview does not advance the render stage while the preview is not in focus, so the scheduled framebuffer readback never completes. To resolve this, enable ****Allow preview to update if not in focus**** in Kanzi Studio.

## See also

[Release notes](release-notes.html)

[Migration guides](migration-guide.html)
