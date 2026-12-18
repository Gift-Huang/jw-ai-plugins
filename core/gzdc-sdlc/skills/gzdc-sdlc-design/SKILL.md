---
name: gzdc-sdlc-design
description: >-
  Enforce pure HTML design-first deliverables under _sdlc/design/<subproject>/ before coding:
  restore complete baseline functional prototypes before overlaying incremental UI changes in offline
  file:// compatible index.html, apply general topological complexity thresholds (default-exempt) for
  flow-*.html with contextual functional-unit link co-location and state-preserving return anchors,
  apply graded user confirmation (auto-sync prototype to Web Server, notify user, and proceed without
  pausing for adjustments or adding standard CRUD within existing features; require explicit user preview
  confirmation for brand-new pages, major structural redesigns, complex flow-*.html topologies, or ambiguous UI specs),
  auto-copy completed prototypes to a configured local or remote Web Server directory (asking upfront at the start
  if unconfigured so the user can view prototypes immediately, overwriting existing files without altering Git behavior),
  and link back to sprint{x.y.z} column 8 '实施详情' (local markdown or Outline).
  Use before implementing frontend/UI changes or high-complexity non-linear/asynchronous workflows.
---

# 纯 HTML 原型与按需流程图规范 (`_sdlc/design/<subproject>/`)

在确认迭代任务后、正式修改业务代码前，所有界面原型与高复杂度业务流程图统一以**纯 HTML** 形式在 `_sdlc/design/<subproject>/`（或 `_ref.md` 指向的原路径）下管理。**不建 `_flowcharts`、`_shared` 等多余目录，不写任何架构图、部署图或 UI 规范说明文档。**

---

## 1. 极简目录结构

```text
_sdlc/design/
├── admin/
│   ├── index.html                       # 完整功能基线 + 增量静态交互原型（高复杂功能局部容器内就近跳 ./flow-*.html）
│   └── flow-refund.html                 # （默认免出，仅命中高复杂拓扑时产出）流程图 HTML（带锚点/路由原位返回 ./index.html#refund）
└── miniapp-recording/
    └── index.html                       # 小程序静态交互原型
```
*(注：二维码、提审截图、营销海报等非编译期静态素材可按需放 `design/<subproject>/assets/` 以防撑爆小程序包体积；纯后端无界面子项目平时不建目录，仅在命中下文必出高复杂拓扑需确认时按需建 `design/<backend>/flow-<topic>.html`。)*

---

## 2. 存量功能基线先行补齐硬标准（杜绝碎片化局部原型）

1. **先核查存量覆盖度，缺基线必先完整还原**：
   - 产出或更新 `_sdlc/design/<subproject>/index.html`（及按需产出的 `flow-<topic>.html`）前，必须先检查该原型文件是否已存在、且是否已完整覆盖本次变更所属的整个存量功能模块/页面视图。
   - 若 `index.html` 尚未创建，或尚未覆盖本次改动宿主功能模块的存量部分，**必须先读取当前代码库真实前端源码（路由与导航骨架、页面布局、存量列表/表单字段及既有交互状态），1:1 逆向还原补齐该整个功能模块的完整存量基线原型，再在完整基线之上叠加本次新增或修改的增量交互**。
2. **严禁局部残缺片段**：
   - 严禁脱离宿主页面上下文仅绘制孤立弹窗、单个局部按钮或残缺表单片段；所有原型变更必须置于完整的所属页面骨架与真实导航上下文中呈现（覆盖正常态、空态与异常态）。

---

## 3. `flow-<topic>.html` 通用拓扑复杂度准入准则（默认免出）

独立业务流程图 `flow-<topic>.html` 的唯一存在价值是廓清**单凭界面原型（`index.html`）或简短文字无法直观推演的复杂执行拓扑**。全局实行**默认免出（Default Exempt）**：

### (a) 通用免出边界（凡属以下低认知负荷拓扑，严禁产出 `flow-*.html`）
1. **单向线性序列**：无论包含多少顺序步骤或分步表单向导，只要主干呈单向顺序推进、无跨阶段逆向状态回退环路；
2. **浅层确定性分流**：仅含单层条件判断（单级 `Yes/No`）或扁平并列分支分流（如前置校验分流与常规错误拦截返回），因果关系通过界面交互态或简短文字即可直观读懂；
3. **同步请求-响应闭环**：无论后端内部串联了多少同步远程调用或命令执行，只要交互时序对发起方而言仍属单次同步等待返回确定结果或错误态的闭环事务，无跨时间窗口异步解耦；
4. **常规数据维护与非拓扑变更**：标准 CRUD、列表查询筛选、导入导出、纯界面视觉/文案/布局调整，以及不改变外部业务状态拓扑的技术重构、性能优化与测试治理。

### (b) 通用必出边界（仅具备以下非线性/跨时序高复杂拓扑特征之一时产出）
1. **深层嵌套决策拓扑**：存在 **≥ 2 层条件嵌套耦合**的组合规则判定，不同路径伴随差异化的状态变更或补偿副作用，单凭界面视图难以直观穷举完整路径矩阵；
2. **含逆向环路的非线性状态机**：存在跨阶段驳回回退、超时自动跃迁、失败降级重试或断点恢复等**有环状态转移（Cyclic Transitions）**；
3. **异步时序解耦与最终一致性编排**：存在跨时间窗口的异步回调、事件队列驱动、定时对账补偿或分布式多阶段协调，涉及乱序到达、幂等处理或部分失败恢复；
4. **高敏一致性与并发控制链路**：涉及账务资损敏感流转、并发资源争抢与原子回滚等零容错核心链路。

---

## 4. `file://` 离线直开、功能上下文就近挂载与原位双向回跳

1. **100% 兼容 `file://` 本地双击直开**：
   - 所有 `index.html` 与按需产出的 `flow-*.html` 必须采用**单文件内联 CSS、原生 JS 与内联 SVG/HTML 流程图**；
   - 严禁依赖本地 HTTP Server、外部后端 API 请求或受浏览器 `file://` CORS 限制的 `<script type="module" src="...">`。
2. **流程图入口「功能单元就近内聚」与「全局壳层严格隔离」** *(仅当命中第 3.(b) 必出边界产出 `flow-<topic>.html` 时适用)*：
   - **功能单元就近内聚**：`index.html` 中指向 `./flow-<topic>.html` 的跳转入口，**必须内聚挂载于该流程所属具体业务功能单元的局部视图容器内**（紧邻触发该业务流的操作控件、局部功能模块头部或所属业务弹窗/抽屉标题区），确保审视该功能时零搜寻成本直达；
   - **全局壳层严格隔离**：**严禁**将特定业务功能的流程图入口提升或堆砌至应用级全局外壳区域（包括全局顶部导航栏、主菜单结构、页脚或全局原型辅助控制条等跨功能公共区域）。
3. **状态保持的原位双向回跳**：
   - `flow-<topic>.html` 提供的返回入口必须携带目标业务功能在 `index.html` 中的对应视图路由标识或定位锚点（如 `href="./index.html#<target-view>"`），确保点击返回时**原位回到触发该流程的具体功能视图上下文**，而非笼统退回根首页。
4. **分级确认机制与回填（「原型必同步防腐化，原功能改动/加 CRUD 告知即继续，新页面必等确认」）**：
   - 凡涉及界面或交互变更，`_sdlc/design/<subproject>/index.html` **必须先行同步更新并自动覆盖拷贝至 Web Server**（确保原型永远与代码保持一致），并将 HTML 路径（免出流程图时显式注明 `免出 flow`）回填至当前活跃 `sprint{x.y.z}`（本地 `_sdlc/scrum/sprint{x.y.z}.md` 或通过 `outline` MCP 更新远端页面）对应条目第 8 列「实施详情」。
   - **是否暂停等待用户/PO 预览确认，严格按以下两级分流**：
     1. **免打断直通（完成原型并同步 Web Server、在消息中告知用户预览地址与改动点后直接继续往下，无需停下等确认）**：
        - **适用范围**（需求明确无歧义时）：
          - ① **原功能/既有页面内的调整优化**：调整布局、样式间距、文案、修复 UI 缺陷（`🐛 缺陷`），或增删改字段/筛选项/操作按钮；
          - ② **在既有功能模块上增加常规增删改查（CRUD）能力**：包括在原功能页面内新增配套的新建/编辑表单弹窗或抽屉、详情查看、删除确认、批量操作与查询筛选等（注：若该既有页面此前尚无基线原型，先逆向源码补齐完整基线再叠加本次变更，同步告知用户预览地址后同样直接继续往下）。
     2. **必须前置确认（完成原型并同步 Web Server 后暂停，把预览地址发给用户/PO，必须等用户确认拍板后再往下推进）**：
        - **命中任一情形**：① **新增独立页面**（新建全新 Page、全新导航菜单路由视图）；② **大幅改版**（既有页面的核心架构颠覆重排或主交互流重构）；③ **涉及复杂流程图**（命中第 3.(b) 必出边界，需新增或修改 `flow-<topic>.html`）；④ **需求存在留白**（具体布局、交互路径或字段规则存在多种理解需用户定夺）。

---

## 5. 原型预览 Web Server 前置检查与自动覆盖同步（不改变 Git 行为）

为确保人类 PO（尤其在飞书群跨服务器协作时）从一开始就能直接打开查看 HTML 原型，**在不改变既有 Git 分支与提交流程的前提下**，执行以下 Web Server 前置询问与自动同步规范：

1. **一开始即检查 Web Server 记录（未配置必先询问确认，否则用户看不到原型）**：
   - 查阅 `_sdlc/README.md`（「原型预览 Web Server」配置项）与 `_sdlc/manifest.json` 的 `designPreview` 字段；
   - **若尚未记录任何 Web Server 配置**，必须在开始时立即向用户询问确认 Web Server 信息：
     - **远程 Web Server（`remote`）**：请用户提供 **远程 IP 地址**（支持 `[用户名@]IP`，如 `root@192.168.101.191`，及非 22 的可选端口）与 **远程文件夹地址**（如 `/var/www/html/prototypes/my-app`），以及可选的浏览器预览 URL 前缀（`previewUrl`）；
     - **本地 Web Server（`local`）**：请用户提供 **本机文件夹地址**（如 `/usr/local/var/www/prototypes/my-app`）及可选 `previewUrl`；
     - **不启用 Web Server 拷贝（`none`）**：若纯本机双击预览无需同步 Web Server，允许用户确认为 `none`（持久化后不再重复追问）。
   - **持久化与机密红线**：拿到用户答复后写入 `_sdlc/README.md` 与 `_sdlc/manifest.json`（如 `"designPreview": {"mode": "remote", "host": "root@192.168.101.191", "port": 22, "targetDir": "/var/www/html/prototypes/my-app", "previewUrl": ""}`）；**严禁在任何入库文件写入明文 SSH 密码或私钥**（远程传输复用本机免密 SSH 公钥）。
2. **原型完成后自动拷贝并覆盖已有文件**：
   - 当 `designPreview.mode` 为 `local` 或 `remote` 时，每次完成 `_sdlc/design/<subproject>/` 下的 `index.html`（及关联 `flow-*.html`、`assets/`）写入后，立即拷贝一份至 Web Server 目标目录 `<targetDir>/<subproject>/`，**若已有同名文件直接原地覆盖**（保留 `<subproject>/` 子目录以确保 `./flow-*.html` 相对跳转不断链且多子项目不互盖，**严禁执行 `rm -rf`**）：
     - **`local` 本机拷贝**：
       ```bash
       mkdir -p "<targetDir>/<subproject>" && cp -Rf "_sdlc/design/<subproject>/." "<targetDir>/<subproject>/"
       ```
     - **`remote` 远程拷贝**（开启 `BatchMode=yes` 防止无头会话挂起等待密码输入）：
       ```bash
       ssh -o BatchMode=yes -p <port> <host> "mkdir -p '<targetDir>/<subproject>'" && scp -o BatchMode=yes -P <port> -r "_sdlc/design/<subproject>/." "<host>:<targetDir>/<subproject>/"
       ```
   - 同步完成后，在回复（或群消息）中告知已覆盖同步的目标文件夹路径（若配置了 `previewUrl` 则附上完整预览链接）。
