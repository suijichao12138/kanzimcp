---
name: Node
version: common
category: properties
description: Kanzi 属性参考：Node
---

## Node

| UI 属性名 | 绑定写法 | 说明 |
|-----------|---------|------|
| `Clip Children` | `Node.ClipChildren` ✅ | Sets whether to clip the child nodes of this node. Kanzi clips the child nodes whose bounding box is completely outside of the bounding box of their parent node… |
| `Content Stretch` | `Node.ContentStretch` ✅ | Sets how the content that belongs to this node is stretched (as opposed to manipulating the actual node size). |
| `Hover` | `Node.Hover` ✅ | Indicates whether a node is the foremost hit testable node under the cursor. |
| `Node.Path` | `Node.Path` ✅ | Full path to the node. |
| `Opacity` | `Node.Opacity` ✅ | Opacity of the node. |
| `Visible` | `Node.Visible` ✅ | When disabled, Kanzi does not render the node. |
| `Visible Amount in Parent` | `Node.VisibleAmountInParent` ✅ | Sets the amount the node is inside its parent. Use the value of this property in shaders to implement fades. Calculated by the parent node. |

