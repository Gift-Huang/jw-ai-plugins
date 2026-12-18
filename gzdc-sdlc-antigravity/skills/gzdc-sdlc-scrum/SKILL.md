---
name: gzdc-sdlc-scrum
description: >-
  Manage cross-subproject Agile Scrum planning in either local _sdlc/scrum/ markdown files or remote
  Outline documents (https://github.com/outline/outline via Outline MCP when _sdlc/scrum/_ref.md exists).
  Enforces Task-First verification, 4-state item classification ('✨ 需求', '🐛 缺陷', '🔧 优化', '🛡️ 安全'),
  upfront clarification to lock type-specific '实施详情' (Implementation Details) with graded HTML prototype
  confirmation before coding, pre-flight auditing of all items for uninterrupted whole-sprint batch execution,
  pure numeric {x.y.z} base-10 versioning, fixed 8-column tables, 6-state lifecycle (including '🔵 待验收' for
  multi-role QA handoff), and permanently locked task IDs.
  Use whenever adding tasks/bugs/optimizations/security items, starting single-item or whole-sprint coding,
  updating task status, or planning sprints.
---

# 跨子项目 Scrum 敏捷计划与整迭代连续执行 (`gzdc-sdlc-scrum`)

## 1. 先判定托管后端（本地 `_sdlc/scrum/` vs Outline MCP）

操作前先检查 **`_sdlc/scrum/_ref.md`** 是否存在：
1. **本地模式（`native` — 无 `_ref.md`）**：直接读写本地 `_sdlc/scrum/{README.md, backlog.md, sprint{x.y.z}.md, completed/}`。
2. **Outline 云端模式（`outline` — 存在 `_sdlc/scrum/_ref.md`）**：
   - 读取 `_sdlc/scrum/_ref.md` 获取 `迭代管理`、`Backlog`、当前活跃 `sprint{x.y.z}` 与 `completed` 的 **Document ID**，全程通过 **`outline` MCP 工具**读写（更新已有页面优先用 `update_document` 的 `editMode: "patch"` 局部替换；新建页面标题走 `title` 参数、正文不以 `# ` 开头、表格页传 `fullWidth: true`）；
   - *(多机/多服务器提醒：因 MCP 凭证存于各机 git-ignored 的 `.agents/mcp_config.json` 不随 Git 推送，若当前角色所在机器尚未挂载 `outline` MCP，先提醒用户在本机配好 MCP 凭证，**严禁因连不上 Outline 而在本地 `_sdlc/scrum/` 新建任何实体 `.md` 文件**；新建下一活跃迭代时同步更新 `_sdlc/scrum/_ref.md`。)*

---

## 2. Git 版本分支与 `.WorkTree` 任务隔离开发规范（按角色分权）

开始任何 Sprint 规划或 Task 编码前，先读取 `_sdlc/manifest.json` 中的 `git` 配置：

1. **未配置 `git` 字段时（首次启动/升级补配）**：
   - **`solo` 或 `@Tech-Lead`**：只读检查本地 Git 状态（无 Git / 仅 1 个分支 / 多个分支），按 `gzdc-sdlc-init` 规则向用户确认是否启用 Git 及选定开发基准分支（`devBranch`），写入 `_sdlc/manifest.json` 与 `_sdlc/README.md`。
   - **`@Developer`**：因受角色门禁保护无权修改 `manifest.json` / `_sdlc/README.md`，**必须先暂停并通知 `@Tech-Lead` 完成 Git 基准分支配置**后再领单开工。
2. **当 `git.enabled == false`（不启用 Git）**：
   - 跳过所有 Git 分支、`git pull/push` 与 worktree 操作，直接在本地文件完成修改、验证与状态更新即可。
3. **当 `git.enabled == true`（启用 Git 分支与 `.WorkTree` 工作流，按角色严格分工）**：
   - **Step A · Sprint 版本分支 `{x.y.z}` 准备（`solo` / `@Tech-Lead` 切分支；`@Developer` 拉取同步）**：
     - **`solo` / `@Tech-Lead`**：每次开始新 Sprint（版本 `{x.y.z}`，如 `1.0.3`）前，检查本地（及远端）是否已存在纯数字版本号分支 `{x.y.z}`；若不存在，从已确认的开发基准分支 `devBranch`（有远端时先 `git pull`）切出：
       ```bash
       git checkout <devBranch>
       git checkout -b {x.y.z}
       ```
       在 `{x.y.z}` 分支完成 `_sdlc/design/` 原型同步与 `sprint{x.y.z}` 第 8 列「实施详情」锁死后，**必须先在 `{x.y.z}` 执行 `git add` + `git commit`**（保持主工作区干净，避免后续 worktree 漏掉最新契约或合并冲突）；`@Tech-Lead` 随后执行 `git push -u origin {x.y.z}` 派单给 `@Developer`（**`@Tech-Lead` 到此止步，严禁执行 Step B/C 创建 `.WorkTree` 编写业务源码**）。
     - **`@Developer`（运行在独立电脑/服务器）**：**严禁仅凭本机旧分支上的 `manifest.json` 盲目 `git pull`**（防止 `@Tech-Lead` 在另一台机器已完成上版归档并切入新版本 `{next}` 后，本机仍停留在旧版本分支）！开工前必按以下三步同步远端最新迭代：
       1. `git fetch origin --prune --tags`；
       2. `git checkout <devBranch> && git pull origin <devBranch>`，重新读取最新 `_sdlc/manifest.json` 的 `currentVersion`（确认真实活跃版本 `{x.y.z}`），若本机仍留有已合入 `<devBranch>` 的历史版本分支（如上一版 `{prev}`），顺手执行 `git branch -d {prev}` 清理本机旧分支；
       3. 切换到活跃版本分支 `git checkout "{x.y.z}" && git pull origin "{x.y.z}"`（本机首次检出用 `git checkout -b "{x.y.z}" --track "origin/{x.y.z}"`），确认主工作区干净后进入 Step B。
   - **Step B · 本机项目同级 `.WorkTree` 隔离开发各 Task（仅 `solo` / `@Developer` 在本机执行，其他角色机器不可见也无需可见）**：
     - 统一在本机项目根目录（repo root folder）的**同级**创建 `.WorkTree` 目录（`../.WorkTree/<项目目录名>/`），每个 Task 基于干净的本地 `{x.y.z}` 版本分支创建独立 worktree 与临时任务分支 `task/<TaskID>`（路径加引号兼容含空格目录名；若中断重入时该分支已存在则直接挂载/复用）：
       ```bash
       mkdir -p "../.WorkTree/<repo-name>"
       git worktree add -b "task/<TaskID>" "../.WorkTree/<repo-name>/<TaskID>" "{x.y.z}"
       ```
     - 在该 worktree 目录内将该 Task 置为 `🟡 进行中`，完成业务代码、单元测试、`delta/{x.y.z}/` 增量脚本开发与本地编译/Lint/单测 + `gzdc-deliverable-auditor` 自检，更新完成/提测状态（`solo` 置为 `✅ 已完成` 或 `🔵 待验收`；`@Developer` 严格置为 `🔵 待验收`），并将变更提交到该 worktree 分支（`git add` + `git commit`）。
   - **Step C · Task 完成后合并回本机版本分支、删除本机 Worktree 并推送（仅 `solo` / `@Developer` 执行）**：
     - 切回本机主工作区的版本分支 `{x.y.z}`（多角色/有远端时**先执行 `git pull origin "{x.y.z}"`** 同步期间 `@QA-Ops` 或 `@Tech-Lead` 在其他机器推送的状态/契约更新，避免后续 push non-fast-forward 冲突），再将 Task 的 worktree 分支合并进来：
       ```bash
       git checkout "{x.y.z}"
       # 若已配置远端 origin（多角色跨机必做）：git pull origin "{x.y.z}"
       git merge --no-ff "task/<TaskID>" -m "feat(<TaskID>): merge task into {x.y.z}"
       ```
     - 若多 Task 并行或远端同步出现合并冲突，须先在 `{x.y.z}` 解决冲突并复跑测试确认全绿；**确认 merge 成功后**，立即删除本机对应的 worktree 并清理临时任务分支（严禁在 merge 失败或冲突未解时删除）：
       ```bash
       git worktree remove "../.WorkTree/<repo-name>/<TaskID>"
       git branch -d "task/<TaskID>"
       ```
     - **跨机提测前必检与弹性链式交接（防漏合 Worktree）**：由于 `.WorkTree` 仅存在于 `@Developer` 本机，`@QA-Ops` 与 `@Tech-Lead` 在其他服务器看不到你的 worktree，因此 `@Developer` 执行 `git push origin {x.y.z}` 提测前，**必须在本机核验 `git worktree list` 确认本次提测 Task 的 worktree 确已合入本地 `{x.y.z}` 且已删除清理**，随后推送远端并默认链式转交 `@QA-Ops` 验收（若遇契约歧义则反馈 `@Tech-Lead`；在多机器人群聊中优先使用群上下文注入的对应角色真实 `@机器人名称` 或按用户当轮显式指令弹性交接）。

---

## 3. 「实施详情」前置锁死与整 Sprint 连续执行 SOP（写码期零追问）

设计第 8 列 **`实施详情`** 的核心目的是：**在 AI 动手写代码前彻底敲定具体技术方案与细节，从而支持整个 Sprint 一气呵成连续编码，写代码过程中无需再停下询问用户**。严格执行以下两大关卡：

### 关卡 A：添加单个条目或直接请求修改代码时
1. **Task-First 与类型定性**：
   - 若用户直接请求修改业务代码/SQL/部署脚本，先核查活跃 `sprint{x.y.z}` 是否已有对应条目；若无，必须先按实际性质定性为 **`✨ 需求` / `🐛 缺陷` / `🔧 优化` / `🛡️ 安全`** 补录条目，严禁无单暗改。
   - **验收打回 vs 新建条目边界**：当前迭代内刚提测的条目未通过 `@QA-Ops` 验收时，**不新建 `🐛 缺陷` 条目**，直接将原条目从 `🔵 待验收` 退回 `🟡 进行中` 修复（防任务表膨胀）；仅当历史已上线功能暴露回归故障时新建 `🐛 缺陷`，审查/巡检/渗透发现存量网络安全或业务安全隐患时新建 `🛡️ 安全`。
2. **检查不确定项并按分级规则处理原型与提问**：
   - 结合代码库现状审视实施方案：凡存在需求边界模糊、多方案选型（如 Option A/B）、表结构或跨端 API 契约未敲定的地方，**必须先向用户询问拍板，确保写入第 8 列 `实施详情` 的是 100% 确定、无悬空问号的具体方案**；
   - **涉及 `has_ui: true` 界面变更时按 `gzdc-sdlc-design` 分级处理**：无论大改小改均须先同步更新 `_sdlc/design/<子项目>/index.html`（缺基线先补齐）；若属**既有页面内的局部明确小改**（调整布局/间距/文案、修 UI 缺陷、增删改明确常规字段/按钮），更新好原型并锁定 `实施详情` 后**无需停下请用户确认原型**，直接进入开发（或派单）；若属**新功能/新页面、既有页面大幅改版/主交互重构、需产出/修改 `flow-<topic>.html` 复杂流程图、或交互细节存在留白**，必须**先请用户预览确认原型**后再锁定开发（仅录入暂不开发置为 `⚪ 待开始`；立即开发则置为 `🟡 进行中` 并零打断写完）。

### 关卡 B：开始整个 Sprint 开发时（默认整迭代连续交付，除非用户指定单做某条目）
当用户指令开始开发当前 Sprint（如“开始做当前 sprint” / “把 `sprint1.2.3` 实现完”）时，**不逐个条目停下请示**，按以下三步执行：
1. **第 1 步：全量预检（Sprint Pre-flight）**
   - 逐条检查该 `sprint{x.y.z}` 内所有待办条目（未 `✅ 已完成` / `🟢 已上线`）的第 2 列 **`类型`** 与第 8 列 **`实施详情`**：是否已按对应类型模板包含具体明确的改动落点与契约？是否为空泛的一句口号？是否仍残留“待确认 / 待定 / TBD / 二选一”等未决信息？涉及 `has_ui: true` 界面变更的条目是否已同步更新完整基线 `index.html`，且命中需确认门槛（新功能/新页面/大幅改版/必出 `flow-*.html`/交互留白）的是否已获用户预览确认？
2. **第 2 步：对缺失确定方案或需确认原型的条目一次性补齐**
   - 若发现有部分条目的 `实施详情` 缺失具体信息、含未决项，或命中原型前置确认门槛但尚未经用户确认，**在动工写任何业务代码前，针对这些条目集中向用户询问确认**（仅属既有页面明确局部小改的原型由 AI 直接同步更新，无需打断用户确认），将确定方案全部回填锁定至各自条目的第 8 列 `实施详情`。
3. **第 3 步：整 Sprint 连续自治编码与测试**
   - 一旦本 Sprint 所有待办条目的 `实施详情` 均已 100% 确定，按优先级与架构依赖顺序（如高危 `🛡️ 安全` / `🔥 紧急` 优先，DB 增量脚本 → 后端契约与服务 → 各前端/客户端 → 单测与构建校验）**连续完成整个 Sprint 的全部条目**；
   - 每推进一个条目实时同步其状态：
     - **单兵全栈模式（`solo`）**：在 `{x.y.z}` 分支提交锁定契约后，每个条目按第 2 节在 `../.WorkTree` 独立开发并合并回 `{x.y.z}`、删除 worktree（`git.enabled: false` 时直接改本地文件），状态按 `⚪ 待开始` → `🟡 进行中` → `✅ 已完成` 流转（亦可按需经 `🔵 待验收` 执行独立 `gzdc-sdlc-qa` 验收）；
     - **多角色弹性链式接力模式（`TechLead` / `Developer` / `QaOps`）**：启用 Git 时围绕版本分支 `{x.y.z}` 串行接力（`git.enabled: false` 时跳过 Git 同步仅改本地文件）——`@Tech-Lead` 从 `devBranch` 切出/同步 `{x.y.z}`，锁死第 8 列「实施详情」与 HTML 原型（完成时覆盖同步至已配置的 Web Server 预览目录；既有页面明确小改直接同步免打断，新页面/新功能/大幅改版/复杂 `flow` 经 PO 确认）后置为 `⚪ 待开始` 并提交 **`git push -u origin {x.y.z}`** 派单；`@Developer` 在 `{x.y.z}` `git pull` 后，于 `../.WorkTree` 按 Task 独立开发自测全绿、置为 **`🔵 待验收`**（严禁越权自评为 `✅ 已完成`），合并回本地 `{x.y.z}` 并删除 worktree 后 **`git push origin {x.y.z}`** 默认链式转交验收角色（`@QA-Ops`）；`@QA-Ops` 在 `{x.y.z}` `git pull` 独立审查与测试服实测通过后置为 **`✅ 已完成`**（未通过退回 `🟡 进行中`，默认直连打回开发角色修复，连续 ≥2 轮未收敛或契约冲突则弹性升级 `@Tech-Lead` / PO）并 **`git push origin {x.y.z}`**（群聊网关内优先按上下文声明的角色机器人真实 `@名称` 或当轮指令点名，不死板写死名字）。
   - **编码全过程严禁再因方案细节停下打断用户**（仅触发删库、写 `full/` 基线等安全红线，或 `@Developer` 发现上游契约矛盾需退回 `@Tech-Lead` 澄清除外）。
   - *(注：若用户明确指定“只做某一个 `Task ID`”，则仅对该指定条目执行预检补齐与编码。)*

---

## 4. 纯数字版本号 (`{x.y.z}`) 与十进制进位规则

- **纯数字规范化**：全流程版本号只使用纯数字 `{x.y.z}`（默认起始 `0.1.0`），不管用户输入 `v`、`version` 还是其他前缀表达，均自动提取为纯数字 `{x.y.z}`。
- 创建下一迭代且用户未指定版本号时，按**十进制逐位逢 9 进 1** 计算（从 `z` 加 1，逢 `9` 归 `0` 向左进 1，如 `0.1.0` -> `0.1.1`、`1.3.9` -> `1.4.0`、`1.9.9` -> `2.0.0`）。

---

## 5. `sprint{x.y.z}` 与 `Backlog` 固定 8 列规范（本地与 Outline 完全同构）

1. **顶部**：
   - 本地 `sprint{x.y.z}.md`：`# Sprint {x.y.z}：<迭代主题>` + `> **迭代目标**：...`（2~3 句话）；
   - Outline `sprint{x.y.z}` 页面：`title` 设为 `sprint{x.y.z}`，正文直接从 `> **迭代目标**：...`（2~3 句话）开始，不写冗余头部属性表或底部重复 DoD。
2. **固定 8 列表格**（列名与顺序严禁增删）：
   `任务ID | 类型 | 任务名称 | 子项目 | 功能模块 | 优先级 | 状态 | 实施详情`
   - **任务ID**：入 `Backlog` 分配 `{短码}-BL-{4位流水}`；首次排入 `sprint{x.y.z}` 定号为 `{短码}-S{x.y.z}-{3位流水}` 并**终身锁定不变**（后续顺延、退回 Backlog 或调整类型均不改号）。
   - **类型**（固定 4 态）：
     - `✨ 需求`：新功能开发、业务需求变更、产品交互迭代；
     - `🐛 缺陷`：功能异常、逻辑错误、兼容性故障、历史已上线功能的回归 Bug；
     - `🔧 优化`：架构重构、技术债清理、性能调优、工程/运维基建完善；
     - `🛡️ 安全`：网络安全与业务安全（鉴权/越权缺陷、SQL 注入/XSS/SSRF、敏感数据脱敏、接口防刷与业务风控绕过、依赖漏洞 CVE 加固、配置/密钥安全）。
   - **任务名称**：一句话清晰概括任务目标。
   - **子项目**：取自 `_sdlc/README.md` 注册的活跃子项目 ID（单体根项目填其注册 ID 如 `app`；跨端用 `+` 连接如 `server+admin`；全局填 `_global`）；严禁排入 `inactive` 冻结子项目。
   - **优先级**：`🔥 紧急` / `🔷 正常` / `🔽 较低`。
   - **状态**（固定 6 态）：`📥 待排期`（仅 `Backlog` 未排期任务使用） / `⚪ 待开始` / `🟡 进行中` / `🔵 待验收`（开发自测全绿提测态） / `✅ 已完成`（验收通过） / `🟢 已上线`。
   - **实施详情**（进入 `🟡 进行中` 前必须具体且零未决项，严禁一句空泛口号，按**「类型」**采用对应 4 段式结构）：
     - **`✨ 需求` / `🔧 优化`**：
       1. **原型/流程引用**：无 UI 变更显式标注 `无 UI 变更免出原型`；涉及 UI 变更时指向已完成「存量功能基线补齐 + 增量叠加」同步更新的 `_sdlc/design/<子项目>/index.html`（既有页面明确小改直接同步更新免打断确认；新功能/新页面/大幅改版/交互留白须获用户预览确认），并按 `gzdc-sdlc-design` 拓扑复杂度准则显式标注 `免出 flow` 或 `需产出 flow-<topic>.html`（就近挂载于功能局部容器并原位回跳）；
       2. **数据与契约变更**：具体 DB 表/字段、`delta/{x.y.z}/` 脚本及跨端 API 请求/响应字段变更；
       3. **核心改动落点与规则**：涉及的子项目模块/文件、核心业务逻辑与异常边界；
       4. **验证标准**：单测、构建或联调验收点。
     - **`🐛 缺陷`** *(默认免出原型与流程图；若修复涉及页面结构/交互变更则同步更新 `index.html`)*：
       1. **复现步骤与现象**：前置条件、触发路径与当前错误表现 vs 期望表现；
       2. **根因定位**：精确到子项目具体模块/文件与问题成因；
       3. **修复方案与影响面**：具体代码/数据修复逻辑及潜在关联模块影响评估；
       4. **回归验证点**：复现用例转单测/接口测试及周边回归检查项。
     - **`🛡️ 安全`** *(默认免出原型与流程图；遵循机密脱敏铁律，严禁写入明文生产密钥、Token 或可被直接利用的生产敏感样本)*：
       1. **风险类型与威胁面**：明确属网络安全或业务安全、受影响子项目/接口/资产与风险危害；
       2. **触发条件与利用路径**：脱敏后的漏洞触发条件、越权路径或风控绕过场景；
       3. **加固方案与权限边界**：鉴权/校验/脱敏/限流风控具体落点，及是否涉及配置加固、密钥轮换或 `delta/{x.y.z}/` 脚本；
       4. **安全验证与回归标准**：**正向验证**（合法业务请求正常可用）+ **负向验证**（原越权/异常载荷/绕过路径已被有效拦截且无敏感日志泄露）。
