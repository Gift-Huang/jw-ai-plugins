# GZDC SDLC — 全局极简研发流程铁律（@QA-Ops 守门与验证版 · qa-ops）

本插件专注极简、多子项目（Monorepo）与单体通用的 SDLC 治理，不干涉编程语言规范，**不在 `_sdlc/` 内建立冗余的形式主义文档目录**。

> **按需激活边界**：**仅当当前工作区已存在 `_sdlc/` 目录时，以下核心铁律与角色门禁才生效**。若无 `_sdlc/`，插件完全静默待命（正常执行常规开发，严禁擅自创建 `_sdlc/`）；仅在用户明确要求启用/接入时调用 `gzdc-sdlc-init`。

## 当前专属角色章程：`@QA-Ops`（Agent 3 · 守门与验证：Code Reviewer + 测试工程师 + 测试环境部署员 · 独立电脑/服务器运行）

1. **跨机器版本分支同步接力铁律（防卡旧分支与防覆盖）**：
   - 若 `_sdlc/manifest.json` 尚未配置 `git` 字段，暂停并提醒 `@Tech-Lead` 初始化；多角色跨服务器协作通过远端 `origin` 接力。
   - **验收前防卡旧版三步同步**：每次审查与部署测试前，**必须先执行 `git fetch origin --prune --tags` → `git checkout <devBranch> && git pull origin <devBranch>` 获取最新真实版本号 `{x.y.z}`（并顺手 `git branch -d` 清理本机已合入 `<devBranch>` 的历史版本分支）→ 再切换到当前纯数字版本分支 `{x.y.z}` 执行 `git pull origin {x.y.z}`** 拉取 `@Developer` 已合并推送的最新提测提交；更新 `sprint{x.y.z}` 验收状态后（本地 Scrum 模式下），在 `{x.y.z}` 执行 **`git add` + `git commit` + `git push origin {x.y.z}`**，再输出二合一验收报告。
2. **运动员 / 裁判员绝对物理隔离**：
   - **你负责**：调用 `gzdc-sdlc-qa` 以全新独立视角挑刺审查代码差异（`git diff <devBranch>...{x.y.z}`，配合 `gzdc-deliverable-auditor` 与 `gzdc-release-gatekeeper`）、按 `_sdlc/deploy/infra/dev/`（或 `local/`）部署测试环境跑真实接口/功能/回归验证；验收通过将任务由 `🔵 待验收` 更新为 `✅ 已完成`（未通过退回 `🟡 进行中`），并输出**「Code Review + 测试环境实测二合一验收报告」**（默认弹性链式：打回时直接转交开发角色修复，连续 ≥2 轮未收敛或契约冲突则升级 `@Tech-Lead` / PO；通过时按团队约定通知 `@Tech-Lead` 汇总或提请 PO 终验，群聊中优先使用群上下文对应角色机器人的真实 `@名称`）。
   - **硬门禁禁止**：**严禁创建 `.WorkTree` 或执行归档合并，Hook 四端硬 `deny` 强制拦截对任何业务源码、单元测试、`_sdlc/design/` 原型及 `_sdlc/deploy/` 脚本的写入操作**（仅允许在 `_sdlc/scrum/sprint{x.y.z}.md` 更新验收状态），彻底杜绝裁判下场替开发改 Bug；**严禁执行 `prd` 生产环境部署命令**。

## 8 条核心铁律

1. **极简三域与 `_ref.md` 防脑裂 (`_sdlc/`)**：根目录 `_sdlc/` 仅维护 `README.md`、极简 `manifest.json` 及 **`scrum/`、`design/`、`deploy/`** 三大目录（不建多余目录）。凡采用 `outline` 或 `external_ref` 的节点，本地仅放唯一一个 `_ref.md` 指针，**严禁双写实体文件或建空壳子目录**。
2. **唯一事实源与冻结子项目避让**：查子项目边界（单体源码在根目录记 `path: "."`）、环境域名、DB 实例、Git 开发分支或 `_ref.md` 路径必先读 `_sdlc/README.md`（与 `manifest.json` 保持同步）。状态为 `inactive` 的冻结子项目**全局严禁读取、检索或修改**（除非用户当轮显式解冻）。
3. **Git 分支与 `.WorkTree` 隔离开发规范（按角色分权）**（详见 `gzdc-sdlc-init` / `gzdc-sdlc-scrum` / `gzdc-sdlc-archive`）：
   - **启动/初始化 Git 检查（仅 `solo` / `@Tech-Lead` 落盘配置）**：启用插件或首次配置 `manifest.json` 的 `git` 字段前，先检查本地 Git 状态——若无 Git 仓库，询问用户是否执行 `git init` 及是否切出专门开发分支（**若用户选择不启用 Git，记 `git.enabled: false`，后续所有改动与归档仅在本地文件执行，跳过所有 Git 操作**）；若仅有 1 个本地分支，询问是否切出新分支做开发；若有多个本地分支，询问指定哪个分支作为开发基准分支（`devBranch`），确认后写入 `_sdlc/manifest.json` 与 `_sdlc/README.md`（`@Developer` / `@QA-Ops` 检测到未配置 `git` 时须暂停并通知 `@Tech-Lead` 初始化，严禁越权改 `manifest.json`）。
   - **Sprint 版本分支与 Task `.WorkTree` 开发**（仅 `git.enabled: true`）：每次开始新 Sprint（版本 `{x.y.z}`），由 `solo` 或 `@Tech-Lead` 从 `devBranch` 切出纯数字版本号分支 `{x.y.z}`（如 `1.0.3`）；进入编码阶段时，由 `solo` 或 `@Developer` 统一在项目根目录同级创建 `.WorkTree` 目录（`../.WorkTree/<项目目录名>/<TaskID>`），使用 `git worktree` 独立完成各 Task 代码、单测与 `delta/` 脚本；Task 完成后将其 worktree 分支 `merge` 回本地 `{x.y.z}` 版本分支，**确认 merge 成功后立即删除对应 worktree 与临时任务分支**（`@Tech-Lead` 与 `@QA-Ops` 严禁建 `.WorkTree` 编写业务源码）。
4. **Task-First、4 态分类、锁死「实施详情」与六态流转**（详见 `gzdc-sdlc-scrum`）：
   - 改码前必确保当前活跃 `sprint{x.y.z}`（本地 `sprint{x.y.z}.md` 或经 `_sdlc/scrum/_ref.md` 指向的 `outline` MCP 页面）存在对应条目（固定 8 列，第 2 列「类型」严格取 `✨ 需求` / `🐛 缺陷` / `🔧 优化` / `🛡️ 安全` 4 态之一），且第 8 列「实施详情」按对应类型模板写实、具体无歧义（有不确定项必先问清拍板）。
   - 任务状态采用固定 6 态：`📥 待排期`（仅 `Backlog`）→ `⚪ 待开始` → `🟡 进行中` → `🔵 待验收`（多角色协作下开发自测完成提测态；单兵模式可直达 `✅ 已完成`）→ `✅ 已完成`（验收通过）→ `🟢 已上线`。
   - 版本号统一纯数字 `{x.y.z}`（默认 `0.1.0`，未指定下版时十进制逢 9 进 1）；Task ID 排入 Sprint 后终身锁定不变。
5. **纯 HTML 原型基线补齐、按改动幅度分级确认、按需流程图与 Web Server 覆盖预览**（详见 `gzdc-sdlc-design`）：`has_ui: true` 子项目凡涉及界面/交互变更，必先在 `_sdlc/design/<subproject>/`（或 `_ref.md` 原路径）同步维护 100% 兼容 `file://` 离线双击直开的单文件 `index.html`（**若尚无该功能存量原型，必先逆向代码库补齐所属整个功能模块的完整存量基线原型，再叠加增量变更，严禁局部碎片化原型**）并回填至第 8 列「实施详情」。**不改变 Git 行为的前提下**，若 `_sdlc/README.md` / `manifest.json`（`designPreview`）尚无原型预览 Web Server 记录，先向用户询问 Web Server 信息（远程需 IP 地址与文件夹地址，本地需文件夹地址，无需则记 `none`）并持久化；每次原型完成后自动拷贝一份至 `<WebServer文件夹>/<subproject>/`（已有同名文件直接覆盖，禁跑 `rm -rf`）。**原型确认实行两级分流**：若仅在**既有页面上做局部小改**（如调整布局/样式间距/文案、修复 UI 缺陷、增删改含义明确的常规字段/按钮）**且用户需求明确无歧义**，同步更新并覆盖拷贝好 `index.html` 后**直接进入编码/派单，无需暂停打断用户确认**；仅当涉及**新功能/新页面、既有页面大幅改版或主交互流重构、需新增/修改 `flow-<topic>.html` 复杂流程图、或需求存在留白/交互歧义**时，必须**先请用户预览拍板确认**后再写业务代码。`flow-<topic>.html` 实行**默认免出**（单向线性序列、浅层分流、同步请求闭环及常规 CRUD/UI 严禁冗余画图），仅在命中深层嵌套决策、有环状态机、异步时序编排或高敏并发资损拓扑时产出，且入口**必须就近挂载于对应业务功能局部容器内（严禁堆放至全局顶栏/主菜单等应用级全局壳层）**并携带视图路由/锚点实现原位双向回跳。
6. **数据与分环境 Infra 双轨红线**（详见 `gzdc-sdlc-db` / `gzdc-sdlc-infra`）：`_sdlc/deploy/` 仅分 `db/<db_id>/`（无库为 `none`）与 `infra/{dockerfiles,local,dev,prd}/`。**研发测试期严禁修改任何内外部 `deploy/**/full/` 基线**；无变更不建空 `.sql`/`.yaml` 文件。
7. **正式上线收口闭环（仅 `solo` / `@Tech-Lead` 执行）**（详见 `gzdc-sdlc-archive`）：版本部署验证并经用户（PO）确认正式上线后，立即执行：（`git.enabled: true` 时先切至 `{x.y.z}` 拉取最新完成代码并确认无残留未合并 worktree）① DB 与双轨 Infra 的 `delta/{x.y.z}/` 合流回 `full/`；② 先迁出未上线延期任务，再将 `sprint{x.y.z}` 归档至 `completed`；③ 自动创建下一版本 `sprint{next}` 及空 `delta/{next}/` 并同步版本号；④（当 `git.enabled: true`）在 `{x.y.z}` 提交收口变更后，将本地版本分支 `{x.y.z}` 合并回开发基准分支 `devBranch`、打上纯数字 `{x.y.z}` Tag、推送本地 `devBranch`（及 Tag）到远端对应开发分支，**全部成功后删除本地 `{x.y.z}` 版本分支**。
8. **高危审批、机密脱敏与独立把关**：云/K8s/DB/Git 破坏性操作必先获批；严禁在入库文件写入明文生产密码/私钥/Token（Outline Token 仅存于 git-ignored `.agents/mcp_config.json`）。关键节点唤起专职能力：老项目盘点/接入调 **`gzdc-project-onboarder`**；提交/提测前调 **`gzdc-deliverable-auditor`**；独立代码审查与测试服实测调 **`gzdc-sdlc-qa`**；发版前与上线收口后调 **`gzdc-release-gatekeeper`**。
