---
name: gzdc-sdlc-design
description: >-
  Enforce pure HTML design-first deliverables under _sdlc/design/<subproject>/ before coding:
  produce offline file:// compatible interactive HTML prototypes (index.html) and bidirectional linked
  flowchart HTML files (flow-*.html), obtain user confirmation, and link back to sprint{x.y.z} (local markdown or Outline).
  Use before implementing frontend/UI changes or complex multi-step business workflows/state machines.
---

# 纯 HTML 原型与双向内链流程图规范 (`_sdlc/design/<subproject>/`)

在确认迭代任务后、正式修改业务代码前，所有原型与复杂业务流程图统一以**纯 HTML** 形式在 `_sdlc/design/<subproject>/`（或 `_ref.md` 指向的原路径）下管理。**不建 `_flowcharts`、`_shared` 等多余目录，不写任何架构图、部署图或 UI 规范说明文档。**

---

## 1. 极简目录结构

```text
_sdlc/design/
├── admin/
│   ├── index.html                       # 管理台零后端依赖静态交互原型（复杂功能处带链接跳 ./flow-*.html）
│   └── flow-refund.html                 # （按需）复杂退款流程图 HTML（顶部带 ← 返回原型 ./index.html 链接）
└── miniapp-recording/
    └── index.html                       # 小程序静态交互原型
```
*(注：二维码、提审截图、营销海报等非编译期静态素材可按需放 `design/<subproject>/assets/` 以防撑爆小程序包体积；纯后端无界面子项目平时不建目录，仅在有极复杂状态机/异步流需确认时按需建 `design/<backend>/flow-<topic>.html`。)*

---

## 2. `file://` 离线直开与双向跳转硬标准

1. **100% 兼容 `file://` 本地双击直开**：
   - 所有 `index.html` 与 `flow-*.html` 必须采用**单文件内联 CSS、原生 JS 与内联 SVG/HTML 流程图**；
   - 严禁依赖本地 HTTP Server、外部后端 API 请求或受浏览器 `file://` CORS 限制的 `<script type="module" src="...">`。
2. **原型与流程图双向链接一站式闭环**：
   - `has_ui: true` 的子项目新增页面、重构布局或复杂交互变更，先更新 `index.html`（覆盖正常态、空态、异常态）；
   - 涉及复杂业务流或状态机时，生成可视化 `flow-<topic>.html`，在 `index.html` 对应功能入口放相对路径链接 `href="./flow-<topic>.html"`，并在 `flow-<topic>.html` 顶部放 `href="./index.html"` 返回按钮，让用户在一个浏览器窗口内无缝切换确认。
3. **确认与回填**：
   - 用户预览确认后，将 HTML 路径回填至当前活跃 `sprint{x.y.z}`（本地 `_sdlc/scrum/sprint{x.y.z}.md` 或通过 `outline` MCP 更新远端 `sprint{x.y.z}` 页面）对应任务（Task）的「实施详情」列，再动手写业务代码。
