---
name: gzdc-sdlc-scrum
description: >-
  Manage cross-subproject Agile Scrum planning in either local _sdlc/scrum/ markdown files or remote
  Outline documents (https://github.com/outline/outline via Outline MCP when _sdlc/scrum/_ref.md exists).
  Enforces Task-First verification, upfront clarification to lock concrete '实施详情' (Implementation Details)
  before coding, pre-flight auditing of all tasks for uninterrupted whole-sprint batch execution, pure numeric
  {x.y.z} base-10 versioning, fixed 7-column tables, 6-state lifecycle (including '🔵 待验收' for multi-role QA handoff),
  and permanently locked task IDs.
  Use whenever adding tasks, starting single-task or whole-sprint coding, updating task status, or planning sprints.
---

# 跨子项目 Scrum 敏捷计划与整迭代连续执行 (`gzdc-sdlc-scrum`)

## 1. 先判定托管后端（本地 `_sdlc/scrum/` vs Outline MCP）

操作前先检查 **`_sdlc/scrum/_ref.md`** 是否存在：
1. **本地模式（`native` — 无 `_ref.md`）**：直接读写本地 `_sdlc/scrum/{README.md, backlog.md, sprint{x.y.z}.md, completed/}`。
2. **Outline 云端模式（`outline` — 存在 `_sdlc/scrum/_ref.md`）**：
   - 读取 `_sdlc/scrum/_ref.md` 获取 `迭代管理`、`Backlog`、当前活跃 `sprint{x.y.z}` 与 `completed` 的 **Document ID**，全程通过 **`outline` MCP 工具**读写（更新已有页面优先用 `update_document` 的 `editMode: "patch"` 局部替换；新建页面标题走 `title` 参数、正文不以 `# ` 开头、表格页传 `fullWidth: true`）；
   - **严禁在本地 `_sdlc/scrum/` 内新建任何实体 `.md` 文件**（新建下一活跃迭代时同步更新 `_sdlc/scrum/_ref.md`）。

---

## 2. 「实施详情」前置锁死与整 Sprint 连续执行 SOP（写码期零追问）

设计第 7 列 **`实施详情`** 的核心目的是：**在 AI 动手写代码前彻底敲定具体技术方案与细节，从而支持整个 Sprint 一气呵成连续编码，写代码过程中无需再停下询问用户**。严格执行以下两大关卡：

### 关卡 A：添加单个 Task 或直接请求修改代码时
1. 若用户直接请求修改业务代码/SQL/部署脚本，先核查活跃 `sprint{x.y.z}` 是否已有对应 Task（若无，必须先补录 Task，严禁无 Task 暗改）。
2. **检查不确定项并前置询问**：结合代码库现状审视该 Task 的实施方案——凡存在需求边界模糊、多方案选型（如 Option A/B）、表结构或跨端 API 契约未敲定的地方，**必须先向用户询问拍板，确保写入 `实施详情` 列的是 100% 确定、无悬空问号的具体方案**（仅录入暂不开发置为 `⚪ 待开始`；立即开发则置为 `🟡 进行中` 并零打断写完）。

### 关卡 B：开始整个 Sprint 开发时（默认整迭代连续交付，除非用户指定单做某 Task）
当用户指令开始开发当前 Sprint（如“开始做当前 sprint” / “把 `sprint1.2.3` 实现完”）时，**不逐个 Task 停下请示**，按以下三步执行：
1. **第 1 步：全量预检（Sprint Pre-flight）**
   - 逐条检查该 `sprint{x.y.z}` 内所有待办 Task（未 `✅ 已完成` / `🟢 已上线`）的 **`实施详情`** 列：是否已包含具体明确的改动落点与契约？是否为空泛的一句口号？是否仍残留“待确认 / 待定 / TBD / 二选一”等未决信息？涉及 `has_ui: true` 界面变更的 Task 是否已完成「存量功能完整基线补齐 + 增量叠加」的 `index.html` 确认？是否已按 `gzdc-sdlc-design` 通用拓扑复杂度准则明确界定 `flow-<topic>.html` 产出或免出？
2. **第 2 步：对缺失确定方案的 Tasks 逐个询问补齐**
   - 若发现有部分 Tasks 的 `实施详情` 缺失具体信息或含未决项，**在动工写任何业务代码前，针对这些缺失的 Tasks 逐个向用户询问确认**（涉及 UI 原型的按 `gzdc-sdlc-design` 先输出并请用户确认原型），将用户拍板的确定方案全部回填锁定至各自 Task 的 `实施详情` 列。
3. **第 3 步：整 Sprint 连续自治编码与测试**
   - 一旦本 Sprint 所有待办 Task 的 `实施详情` 均已 100% 确定，按架构依赖顺序（如 DB 增量脚本 → 后端契约与服务 → 各前端/客户端 → 单测与构建校验）**连续完成整个 Sprint 的全部 Tasks**；
   - 每推进一个 Task 实时同步其状态：
     - **单兵全栈模式（`solo`）**：`⚪ 待开始` → `🟡 进行中` → `✅ 已完成`（亦可按需经 `🔵 待验收` 执行独立 `gzdc-sdlc-qa` 验收）；
     - **多角色接力模式（`TechLead` / `Developer` / `QaOps`）**：开工前必先 **`git pull`**；`@Tech-Lead` 锁死「实施详情」与 HTML 原型后置为 `⚪ 待开始` 并 **`git push`** 派单；`@Developer` `git pull` 后置为 `🟡 进行中`，完成代码与本地编译/Lint/单测全绿后置为 **`🔵 待验收`** 并 **`git push`** 通知 `@QA-Ops`（严禁越权自评为 `✅ 已完成`）；`@QA-Ops` `git pull` 独立审查与测试服实测通过后才置为 **`✅ 已完成`**（未通过退回 `🟡 进行中`）并 **`git push`**。
   - **编码全过程严禁再因方案细节停下打断用户**（仅触发删库、写 `full/` 基线等安全红线，或 `@Developer` 发现上游契约矛盾需退回 `@Tech-Lead` 澄清除外）。
   - *(注：若用户明确指定“只做某一个 `Task ID`”，则仅对该指定 Task 执行预检补齐与编码。)*

---

## 3. 纯数字版本号 (`{x.y.z}`) 与十进制进位规则

- **纯数字规范化**：全流程版本号只使用纯数字 `{x.y.z}`（默认起始 `0.1.0`），不管用户输入 `v`、`version` 还是其他前缀表达，均自动提取为纯数字 `{x.y.z}`。
- 创建下一迭代且用户未指定版本号时，按**十进制逐位逢 9 进 1** 计算（从 `z` 加 1，逢 `9` 归 `0` 向左进 1，如 `0.1.0` -> `0.1.1`、`1.3.9` -> `1.4.0`、`1.9.9` -> `2.0.0`）。

---

## 4. `sprint{x.y.z}` 与 `Backlog` 固定 7 列规范（本地与 Outline 完全同构）

1. **顶部**：
   - 本地 `sprint{x.y.z}.md`：`# Sprint {x.y.z}：<迭代主题>` + `> **迭代目标**：...`（2~3 句话）；
   - Outline `sprint{x.y.z}` 页面：`title` 设为 `sprint{x.y.z}`，正文直接从 `> **迭代目标**：...`（2~3 句话）开始，不写冗余头部属性表或底部重复 DoD。
2. **固定 7 列表格**（列名与顺序严禁增删）：
   `任务ID | 任务名称 | 子项目 | 功能模块 | 优先级 | 状态 | 实施详情`
   - **任务ID**：入 `Backlog` 分配 `{短码}-BL-{4位流水}`；首次排入 `sprint{x.y.z}` 定号为 `{短码}-S{x.y.z}-{3位流水}` 并**终身锁定不变**（后续顺延或退回 Backlog 均不改号）。
   - **任务名称**：一句话清晰概括任务目标。
   - **子项目**：取自 `_sdlc/README.md` 注册的活跃子项目 ID（单体根项目填其注册 ID 如 `app`；跨端用 `+` 连接如 `server+admin`；全局填 `_global`）；严禁排入 `inactive` 冻结子项目。
   - **优先级**：`🔥 紧急` / `🔷 正常` / `🔽 较低`。
   - **状态**（固定 6 态）：`📥 待排期`（仅 `Backlog` 未排期任务使用） / `⚪ 待开始` / `🟡 进行中` / `🔵 待验收`（开发自测全绿提测态） / `✅ 已完成`（验收通过） / `🟢 已上线`。
   - **实施详情**（进入 `🟡 进行中` 前必须具体且零未决项，按实际涉及面分 `1. 2. 3.` 编号写实，严禁一句空泛口号）：
     1. **原型/流程引用**：涉及 UI 变更时指向已完成「存量功能基线补齐 + 增量叠加」确认的 `_sdlc/design/<子项目>/index.html`；同时按 `gzdc-sdlc-design` 通用拓扑复杂度准则前置定性流程图——仅命中深层嵌套决策/有环状态机/异步时序编排/高敏并发拓扑时显式标注 `需产出 flow-<topic>.html`（就近挂载于功能局部容器并原位回跳），单向线性序列、浅层分流、同步请求闭环及常规 CRUD/UI 显式标注 `免出 flow`；
     2. **数据与契约变更**：具体 DB 表/字段、`delta/{x.y.z}/` 脚本及跨端 API 请求/响应字段变更；
     3. **核心改动落点与规则**：涉及的子项目模块/文件、核心业务逻辑与异常边界；
     4. **验证标准**：单测、构建或联调验收点。
