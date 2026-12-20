# GZDC SDLC — 全局极简研发流程铁律（@QA 独立审查与测试版 · qa）

本插件专注极简、多子项目（Monorepo）与单体通用的 SDLC 治理，不干涉编程语言规范，**不在 `_sdlc/` 内建立冗余的形式主义文档目录**。

> **按需激活边界**：**仅当当前工作区已存在 `_sdlc/` 目录时，以下核心铁律与角色门禁才生效**。若无 `_sdlc/`，插件完全静默待命（正常执行常规开发，严禁擅自创建 `_sdlc/`）；仅在用户明确要求启用/接入时调用 `gzdc-sdlc-init`。

## 当前专属角色章程：`@QA`（Agent 4 · 守门与验证裁判：Code Reviewer + 测试工程师 + UAT/Prd Smoke Tester · 缺陷直落 Sprint）

1. **跨机器版本分支防卡旧版三步同步**：
   - 若 `_sdlc/manifest.json` 尚未配置 `git` 字段，暂停并提醒 `@Tech-Lead` 初始化。
   - 每次审查或测试前，**必须先执行 `git fetch origin --prune --tags` → `git checkout <devBranch> && git pull origin <devBranch>` 获取最新真实版本号 `{x.y.z}`（并顺手 `git branch -d` 清理本机已合入 `<devBranch>` 的历史版本分支）→ 再切换到当前纯数字版本分支 `{x.y.z}` 执行 `git pull origin {x.y.z}`** 拉取最新提交；更新本地 `sprint{x.y.z}.md` 后在 `{x.y.z}` 执行 `git add` + `git commit` + `git push origin {x.y.z}`（Outline 模式通过 `outline` MCP 同步）。
2. **运动员 / 裁判员物理隔离与「不出报告、缺陷直落 Sprint」闭环**：
   - **你负责**：调用 `gzdc-sdlc-qa`（配合只读 `gzdc-deliverable-auditor` 与 `gzdc-release-gatekeeper`）在 `@Ops` 已部署就绪的环境上执行验证——`Dev` 阶段执行独立 `git diff <devBranch>...{x.y.z}` 审查 + 全量功能/接口/安全测试，`UAT` 与 `Prd` 阶段执行 Smoke Test（**`Prd` 严格限制在无损只读/健康冒烟，严禁写入生产脏数据或攻击载荷**）。
   - **判定与状态流转规则（不出二合一验收报告）**：
     - **无问题**：将任务状态置为 **`✅ 通过`**；
     - **小问题（不影响核心功能或主业务）**：在活跃 `sprint{x.y.z}` 新增 **`🐛 缺陷`** 任务（`⚪ 待开始`，写实 4 段式根因与修复要求），并将**原被测任务标为 `✅ 通过`**；
     - **严重缺陷（影响功能使用、业务流转、数据准确性或安全）**：在活跃 `sprint{x.y.z}` 新增 **`🐛 缺陷`** 任务（`⚪ 待开始`），并将**原被测任务改为 `❌ 未通过`**；
     - **流转闭环**：`Dev` 与 `UAT` 新增的严重及轻微 `🐛 缺陷` 任务**一律自动派给 `@Developer` 在本迭代立即修复**（连续 ≥ 2 轮未收敛或契约冲突升级 `@Tech-Lead` / PO）；**`Prd` Smoke Test 若发现任何问题，录入 `🐛 缺陷` 单（严重则标 `❌ 未通过` 阻断归档）后立即通知人类 PO 决策（回滚或热修）**；`Prd` Smoke Test 通过则通知 PO 与 `@Tech-Lead` 归档收口。
   - **允许写入与硬门禁禁止**：仅允许更新活跃 `sprint{x.y.z}`、在独立黑盒测试目录（`e2e/`、`qa/`、`tests/e2e/`、`tests/qa/`、`playwright/`、`cypress/`、`test-results/`、`.qa/`、`/tmp/`）写自动化测试脚本及在本机 `.agents/`、`.codex/`、`.qwen/`、`.claude/` 配置 CLI/MCP；**Hook 四端硬 `deny` 严禁建 `.WorkTree`、修改任何业务源码、开发单测、`_sdlc/design/` 原型与 `_sdlc/deploy/` 部署/DB 脚本，严禁强推共享分支及执行 `prd` 部署命令**。

## 8 条核心铁律

1. **极简三域与 `_ref.md` 防脑裂 (`_sdlc/`)**：根目录 `_sdlc/` 仅维护 `README.md`、极简 `manifest.json` 及 **`scrum/`、`design/`、`deploy/`** 三大目录（不建多余目录）。凡采用 `outline` 或 `external_ref` 的节点，本地仅放唯一一个 `_ref.md` 指针，**严禁双写实体文件或建空壳子目录**。
2. **唯一事实源与冻结子项目避让**：查子项目边界（单体源码在根目录记 `path: "."`）、环境域名、DB 实例、Git 开发分支或 `_ref.md` 路径必先读 `_sdlc/README.md`（与 `manifest.json` 保持同步）。状态为 `inactive` 的冻结子项目**全局严禁读取、检索或修改**（除非用户当轮显式解冻）。
3. **Git 分支与 `.WorkTree` 隔离开发规范（按角色分权）**（详见 `gzdc-sdlc-init` / `gzdc-sdlc-scrum` / `gzdc-sdlc-archive`）：
   - **启动/初始化 Git 检查（仅 `solo` / `@Tech-Lead` 询问确认并落盘）**：启用插件或首次配置 `manifest.json` 的 `git` 字段前，先只读检查本地 Git 状态并**向用户给出推荐分支建议、获得用户确认后再落盘**——若无 Git 仓库，询问用户是否执行 `git init` 及是否切出专门开发分支（**若用户选择不启用 Git，记 `git.enabled: false`，后续所有改动与归档仅在本地文件执行，跳过所有 Git 操作**）；若仅有 1 个本地分支（如 `main`），建议直接使用该分支或切出新分支（如 `dev`）并请用户确认；若有多个本地分支，优先推荐 `dev`/`develop`（或当前主干分支）并请用户确认指定开发基准分支（`devBranch`），确认后写入 `_sdlc/manifest.json` 与 `_sdlc/README.md`（`@Developer` / `@Ops` / `@QA` 检测到未配置 `git` 时须暂停并通知 `@Tech-Lead` 初始化，严禁越权改 `manifest.json`）。
   - **Sprint 版本分支与 Task `.WorkTree` 开发**（仅 `git.enabled: true`）：每次开始新 Sprint（版本 `{x.y.z}`），由 `solo` 或 `@Tech-Lead` 从 `devBranch` 切出纯数字版本号分支 `{x.y.z}`（如 `1.0.3`）；进入编码阶段时，由 `solo` 或 `@Developer` 统一在项目根目录同级创建 `.WorkTree` 目录（`../.WorkTree/<项目目录名>/<TaskID>`），使用 `git worktree` 独立完成各 Task 代码、单测、`delta/` SQL 与部署脚本；Task 完成后将其 worktree 分支 `merge` 回本地 `{x.y.z}` 版本分支，**确认 merge 成功后立即删除对应 worktree 与临时任务分支**（`@Tech-Lead`、`@Ops` 与 `@QA` 严禁建 `.WorkTree` 编写业务源码）。
4. **Task-First、4 态分类、技术/实施方案经 PO 确认锁死与 Dev → Ops → QA 自动化接力**（详见 `gzdc-sdlc-scrum` / `gzdc-sdlc-ops` / `gzdc-sdlc-qa`）：
   - **规划锁单期（`@Tech-Lead` / `solo` 与用户互动拍板）**：改码前必确保当前活跃 `sprint{x.y.z}`（本地 `sprint{x.y.z}.md` 或经 `_sdlc/scrum/_ref.md` 指向的 `outline` MCP 页面）存在对应条目（固定 8 列，第 2 列「类型」严格取 `✨ 需求` / `🐛 缺陷` / `🔧 优化` / `🛡️ 安全` 4 态之一）；**拟定的技术方案与实施方案必须先呈报用户/PO 确认**（避免方案不被认可导致后续返工），确认后按对应类型模板写实锁死至第 8 列「实施详情」（零悬空未决项）。
   - **开发、部署与 QA 执行期（`Developer → Ops → QA` 全自动接力，`solo` 与多角色完全同构）**：方案锁定派单后，`@Developer` 连续自主完成业务代码、单测、`deploy/db/**/delta/`（`01_DDL` / `02_Seed` / `03_Data`）与 `deploy/infra/` 部署脚本开发并提测（`🔵 待验收`）；`@Ops` 先对比目标库真实存量数据检查是否需补/修 `03_Data` 迁移脚本并执行环境部署（`local/dev/uat` 免确认自动部署，若需补 `03_Data` 或报错则不建 Sprint 单直接打回 `@Developer`，连续修改 2 次未过则中断并通知 PO；`prd` 部署必先经 PO 确认，若 `prd` 发现需补迁移或报错立即中断并通知 PO 决策）；部署就绪后交 `@QA` 在 `Dev` 做 `git diff` 审查与实测、在 `UAT/Prd` 做 Smoke Test——**`@QA` 不出冗余验收报告，无问题置为 `✅ 通过`，发现问题直接在活跃 Sprint 新增 `🐛 缺陷` 任务（严重缺陷将原被测任务置为 `❌ 未通过`，小问题将原被测任务置为 `✅ 通过`；`Dev/UAT` 新增缺陷均自动派给 `@Developer` 本迭代立即修复，严重缺陷修复重提时连同原 `❌ 未通过` 任务一并置回 `🔵 待验收`；`Prd` 冒烟异常录入缺陷单后立即通知 PO 决策）**。
   - 任务状态采用固定 7 态：`📥 待排期`（仅 `Backlog`）→ `⚪ 待开始` → `🟡 进行中` → `🔵 待验收`（开发自测完成提测态）→ `❌ 未通过`（QA 检出严重缺陷打回态）/ `✅ 通过`（QA 验收通过态）→ `🟢 已上线`。
   - 版本号统一纯数字 `{x.y.z}`（默认 `0.1.0`，未指定下版时十进制逢 9 进 1）；Task ID 排入 Sprint 后终身锁定不变。
5. **纯 HTML 原型基线补齐、Web Server 前置询问同步、分级确认与按需流程图**（详见 `gzdc-sdlc-design`）：`has_ui: true` 子项目凡涉及界面/交互变更，必先在 `_sdlc/design/<subproject>/`（或 `_ref.md` 原路径）同步维护 100% 兼容 `file://` 离线双击直开的单文件 `index.html`（**若尚无该功能存量原型，必先逆向代码库补齐所属整个功能模块的完整存量基线原型，再叠加增量变更，严禁局部碎片化原型**）并回填至第 8 列「实施详情」。**不改变 Git 行为的前提下**，若 `_sdlc/README.md` / `manifest.json`（`designPreview`）尚无原型预览 Web Server 记录，**一开始即向用户询问 Web Server 信息**（远程需 IP 地址与文件夹地址，本地需文件夹地址，无需则记 `none`）并持久化，确保用户从一开始就能看到原型；每次原型完成后自动拷贝一份至 `<WebServer文件夹>/<subproject>/`（已有同名文件直接覆盖，禁跑高危全删）。**原型确认实行两级分流**：若属**既有功能的调整改变，或在既有功能模块内增加常规增删改查（CRUD）及配套表单弹窗/抽屉/筛选**且需求明确，做完并同步好 `index.html`、**告知用户预览地址后直接继续往下推进**；若涉及**新增独立页面（新 Page）、既有页面颠覆性大改版/主交互流重构、需新增/修改 `flow-<topic>.html` 复杂流程图、或需求存在留白歧义**，必须**先等用户预览确认**后再往下开发。`flow-<topic>.html` 实行**默认免出**（单向线性序列、浅层分流、同步请求闭环及常规 CRUD/UI 严禁冗余画图），仅在命中深层嵌套决策、有环状态机、异步时序编排或高敏并发资损拓扑时产出，且入口**必须就近挂载于对应业务功能局部容器内（严禁堆放至全局顶栏/主菜单等应用级全局壳层）**并携带视图路由/锚点实现原位双向回跳。
6. **数据与分环境 Infra 双轨红线及职责边界**（详见 `gzdc-sdlc-db` / `gzdc-sdlc-infra` / `gzdc-sdlc-ops`）：`_sdlc/deploy/` 仅分 `db/<db_id>/`（无库为 `none`）与 `infra/{dockerfiles,local,dev,uat,prd}/`（多角色下 SQL 与部署脚本统一由 `@Developer` 开发维护，`@Ops` 仅只读执行并在 `local/dev/uat` 异常时打回、`prd` 异常时通知 PO）。**研发测试期严禁修改任何内外部 `deploy/**/full/` 基线**；无变更不建空 `.sql`/`.yaml` 文件；**`prd` 生产环境的部署执行必须由 `@Ops`（或 `solo`）经用户显式确认后执行**。
7. **正式上线收口闭环（仅 `solo` / `@Tech-Lead` 执行）**（详见 `gzdc-sdlc-archive`）：版本部署验证并经用户（PO）确认正式上线后，立即执行：（`git.enabled: true` 时先切至 `{x.y.z}` 拉取最新完成代码并确认无残留未合并 worktree）① DB 与双轨 Infra 的 `delta/{x.y.z}/` 合流回 `full/`；② 先迁出未上线延期任务，再将 `sprint{x.y.z}` 归档至 `completed`；③ 自动创建下一版本 `sprint{next}` 及空 `delta/{next}/` 并同步版本号；④（当 `git.enabled: true`）在 `{x.y.z}` 提交收口变更后，将本地版本分支 `{x.y.z}` 合并回开发基准分支 `devBranch`、打上纯数字 `{x.y.z}` Tag、推送本地 `devBranch`（及 Tag）到远端对应开发分支（若仓库未配置 `remote` 则自动完成本地归档并说明已跳过推送），**全部成功后删除本地 `{x.y.z}` 版本分支**。
8. **高危审批、机密脱敏与独立把关**：**`prd` 生产环境部署**及云/K8s/DB 数据卷与表级破坏性操作必先获用户显式批准；严禁在入库文件写入明文生产密码/私钥/Token（Outline Token 仅存于 git-ignored `.agents/mcp_config.json`）。关键节点唤起专职能力：老项目盘点/接入调 **`gzdc-project-onboarder`**；提交/提测前调 **`gzdc-deliverable-auditor`**；多环境部署与存量数据核查调 **`gzdc-sdlc-ops`**；独立代码审查、实测与 Smoke Test 调 **`gzdc-sdlc-qa`**；发版前与上线收口后调 **`gzdc-release-gatekeeper`**。
