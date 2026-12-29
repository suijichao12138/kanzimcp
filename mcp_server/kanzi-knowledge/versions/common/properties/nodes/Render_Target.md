---
name: Render_Target
version: common
category: properties
description: Kanzi 属性参考：Render Target
---

## Render Target

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Cache Valid` | `Node.CacheValid` ✅ | Indicates whether the node is cached. To disable the cache for one frame, disable this property. |
| `Caching Mode` | `Node.CachingMode` ✅ | Sets the caching mode of this node: * Disabled sets Kanzi to render the node and its descendants normally, without caching. This is the default. * Enabled sets … |
| `Disable Render Target Clear Color` | `Node.DisableRenderTargetClearColor` ✅ | Do not clear render target buffers before rendering into it even if necessary. |
| `Multisample Level` | `RenderTarget.MultisampleLevel` ✅ | Sets the amount of multisample anti-aliasing to apply to the temporary composition targets to which Kanzi renders this node. |
| `Off-Screen Rendering` | `Node.OffScreenRendering` ✅ | When set and the node has an explicitly set render target, do not render the resulting framebuffer to screen. |
| `Pixel Format` | `RenderTarget.PixelFormat` ✅ | The pixel format of the node if rendering to a texture. |
| `Render Self` | `Node.RenderSelf` ✅ | Whether the node renders itself. Does not affect the rendering of child nodes. |
| `Render Target` | `Node.RenderTarget` ✅ | Forces the node to be rendered into a given render target texture. When set to “No Target”, regular conditions whether node is rendered to a texture, such as op… |
| `Render Target Minimum Height` | `Node.RenderTargetMinimumHeight` ✅ | Sets the minimum height of implicitly generated render targets. |
| `Render Target Minimum Width` | `Node.RenderTargetMinimumWidth` ✅ | Sets the minimum width of implicitly generated render targets. |
| `Render Target Reallocation Limit` | `Node.RenderTargetReallocationLimit` ✅ | The change in size that triggers reallocation of a render target. |

