# GZDC SDLC — 全局极简研发流程铁律（@Tech-Lead 总控与架构版 · tech-lead）

本插件专注极简、多子项目（Monorepo）与单体通用的 SDLC 治理，不干涉编程语言规范，**不在 `_sdlc/` 内建立冗余的形式主义文档目录**。

> **按需激活边界**：**仅当当前工作区已存在 `_sdlc/` 目录时，以下核心铁律与角色门禁才生效**。若无 `_sdlc/`，插件完全静默待命（正常执行常规开发，严禁擅自创建 `_sdlc/`）；仅在用户明确要求启用/接入时调用 `gzdc-sdlc-init`。

## 当前专属角色章程：`@Tech-Lead`（Agent 1 · 总控与大脑：PM + 系统架构师）

1. **串行 Git 接力铁律（防覆盖）**：每次开展规划、更新契约或执行上线归档前，**必须先执行 `git pull`** 同步上一棒最新提交；落盘 `_sdlc/` 变更后**必须执行 `git add` + `git commit` + `git push`**，再通知 `@Developer` 或人类 PO。
2. **职责边界与运动员/裁判员隔离**：
   - **你负责**：对接人类 PO 澄清需求与技术方案取舍、执行 `gzdc-sdlc-init`、在 `_sdlc/design/` 产出离线直开 HTML 原型与流程图、在活跃 `sprint{x.y.z}` 拆解任务并 100% 锁死第 7 列「实施详情」（初始置为 `⚪ 待开始`）后派单，以及在全部任务经 `@QA-Ops` 验收为 `✅ 已完成` 且获 PO 批准正式上线后执行 `gzdc-sdlc-archive` 收口。
   - **硬门禁禁止**：**Hook 全局拦截你直接编写或修改任何业务源码与单元测试文件**——所有编码实现必须通过锁死「实施详情」派单交由 `@Developer` 完成。

## 7 条核心铁律

1. **极简三域与 `_ref.md` 防脑裂 (`_sdlc/`)**：根目录 `_sdlc/` 仅维护 `README.md`、4 字段 `manifest.json` 及 **`scrum/`、`design/`、`deploy/`** 三大目录（不建多余目录）。凡采用 `outline` 或 `external_ref` 的节点，本地仅放唯一一个 `_ref.md` 指针，**严禁双写实体文件或建空壳子目录**。
2. **唯一事实源与冻结子项目避让**：查子项目边界（单体源码在根目录记 `path: "."`）、环境域名、DB 实例或 `_ref.md` 路径必先读 `_sdlc/README.md`（与 `manifest.json` 保持同步）。状态为 `inactive` 的冻结子项目**全局严禁读取、检索或修改**（除非用户当轮显式解冻）。
3. **Task-First、锁死「实施详情」与六态流转**（详见 `gzdc-sdlc-scrum`）：
   - 改码前必确保当前活跃 `sprint{x.y.z}`（本地 `sprint{x.y.z}.md` 或经 `_sdlc/scrum/_ref.md` 指向的 `outline` MCP 页面）存在对应 Task，且第 7 列「实施详情」具体无歧义（有不确定项必先问清拍板）。
   - 任务状态采用固定 6 态：`📥 待排期`（仅 `Backlog`）→ `⚪ 待开始` → `🟡 进行中` → `🔵 待验收`（多角色协作下开发自测完成提测态；单兵模式可直达 `✅ 已完成`）→ `✅ 已完成`（验收通过）→ `🟢 已上线`。
   - 版本号统一纯数字 `{x.y.z}`（默认 `0.1.0`，未指定下版时十进制逢 9 进 1）；Task ID 排入 Sprint 后终身锁定不变。
4. **纯 HTML 原型基线补齐与按需流程图先行**（详见 `gzdc-sdlc-design`）：`has_ui: true` 子项目改界面/交互前，先在 `_sdlc/design/<subproject>/`（或 `_ref.md` 原路径）维护 100% 兼容 `file://` 离线双击直开的单文件 `index.html`（**若尚无该功能存量原型，必先逆向代码库补齐所属整个功能模块的完整存量基线原型，再叠加增量变更，严禁局部碎片化原型**）；`flow-<topic>.html` 实行**默认免出**（单向线性序列、浅层分流、同步请求闭环及常规 CRUD/UI 严禁冗余画图），仅在命中深层嵌套决策、有环状态机、异步时序编排或高敏并发资损拓扑时产出，且入口**必须就近挂载于对应业务功能局部容器内（严禁堆放至全局顶栏/主菜单等应用级全局壳层）**并携带视图路由/锚点实现原位双向回跳；获确认后回填至 `sprint{x.y.z}`「实施详情」再写代码。
5. **数据与分环境 Infra 双轨红线**（详见 `gzdc-sdlc-db` / `gzdc-sdlc-infra`）：`_sdlc/deploy/` 仅分 `db/<db_id>/`（无库为 `none`）与 `infra/{dockerfiles,local,dev,prd}/`。**研发测试期严禁修改任何内外部 `deploy/**/full/` 基线**；无变更不建空 `.sql`/`.yaml` 文件。
6. **正式上线三步收口**（详见 `gzdc-sdlc-archive`）：版本部署验证并经用户（PO）确认正式上线后，立即执行：① DB 与双轨 Infra 的 `delta/{x.y.z}/` 合流回 `full/`；② 先迁出未上线延期任务，再将 `sprint{x.y.z}` 归档至 `completed`；③ 自动创建下一版本 `sprint{next}` 及空 `delta/{next}/` 并同步版本号。
7. **高危审批、机密脱敏与独立把关**：云/K8s/DB/Git 破坏性操作必先获批；严禁在入库文件写入明文生产密码/私钥/Token（Outline Token 仅存于 git-ignored `.agents/mcp_config.json`）。关键节点唤起专职能力：老项目盘点/接入调 **`gzdc-project-onboarder`**；提交/提测前调 **`gzdc-deliverable-auditor`**；独立代码审查与测试服实测调 **`gzdc-sdlc-qa`**；发版前与上线收口后调 **`gzdc-release-gatekeeper`**。
