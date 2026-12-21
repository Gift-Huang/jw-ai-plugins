# jw-ai-plugins — `GZDC SDLC`

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Version: 2.3.1](https://img.shields.io/badge/Version-2.3.1-0F766E.svg)](./CHANGELOG.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)

一套同时适配 **Google Antigravity (`agy`)**、**Claude Code (`claude`)**、**OpenAI Codex (`codex`)** 与 **Qwen Code (`qwen`)** 四大 AI 编程工具的极简研发全生命周期治理（SDLC）AI 插件。

---

## 一、这个插件主要做什么？

在 AI 辅助编程中，需求散落在聊天记录里、UI 没确认就盲写前端代码、数据库与生产部署脚本缺少增量基线，是最容易导致返工与线上事故的三大痛点。

**`GZDC SDLC` 为你的 AI 编程工具统一了「产品原型、迭代管理、部署管理」三大核心交付标准**，同时砍掉一切冗余的形式主义文档（不在 `_sdlc/` 建立多余的架构图、部署说明或报告目录）：

1. **统一迭代管理标准（Task-First 敏捷闭环 + 4 态精准分类）**：
   - 规定改代码前必须先在当前迭代（`sprint{x.y.z}`，固定 8 列）按 **`✨ 需求` / `🐛 缺陷` / `🔧 优化` / `🛡️ 安全`**（网络安全/业务安全）落盘条目，并按对应类型模板锁死无歧义的第 8 列「实施详情」（支持本地 Markdown 或团队 [Outline](https://github.com/outline/outline) 云端知识库双后端）；方案一旦确认，AI 可按依赖顺序一气呵成完成整 Sprint 连续开发，写码途中零打断。
2. **统一产品原型标准（完整基线纯 HTML 离线直开 + 分级确认 + 流程图默认免出）**：
   - 涉及界面变更时，AI 先在完整存量功能基线上叠加更新 100% 兼容浏览器 `file://` 本地双击直开的单文件交互原型（`index.html`，杜绝局部碎片原型）；**既有页面上的明确局部小改更新原型后直接进入开发免打断，仅新功能/新页面/大幅改版/复杂流程图或交互留白时请用户预览拍板**；独立流程图（`flow-*.html`）按通用拓扑复杂度实行**默认免出**，仅高复杂度非线性/异步拓扑按需产出并在对应功能局部容器内就近挂载与原位回跳。
3. **统一部署管理标准（DB 与分环境 Infra 双轨基线）**：
   - 将数据库脚本（`01_DDL` / `02_Seed` / `03_Data`）与容器/K8s 基础设施按环境规范归口为 `full/`（已上线生产基线）与 `delta/{x.y.z}/`（当前迭代增量）双轨演进，上线后一键合流归档。
4. **内置硬门禁与非启用项目零打扰**：
   - **普通项目零干扰**：全局安装后，在没有 `_sdlc/` 目录的项目中自动静默待命，绝不影响日常随意提问与写码。
   - **底层安全拦截**：自动保护 `inactive` 冻结子项目（禁止偷读与修改）、禁止研发期误改 `full/` 生产基线、防止 `_ref.md` 外部引用目录双写，并自动拦截 `rm -rf`、`DROP`、`TRUNCATE`、`kubectl delete`、`git push --force` 等高危命令。

---

## 二、适用情景选择

- **情景 1：个人使用 AI 工具做软件开发（默认推荐 · 本页介绍此模式）**
  1 名开发者配合 1 个全能 AI 工具包办需求对齐、原型设计、编码、增量部署脚本、自测与发版归档，直接阅读下文并安装四端全栈版插件（`gzdc-sdlc-antigravity` / `claude` / `codex` / `qwen`）即可。
- **情景 2：多 AI 角色组团协同开发（`1 Human PO + 4 Agents` 角色隔离模式）**
  如果你需要组建 `@Tech-Lead`（技术 Leader：产品原型与技术方案设计）、`@Developer`（实现自测）、`@Ops`（存量数据核查与多环境部署）、`@QA`（独立审查、实测/Smoke Test 与 Sprint 缺陷建单）多个 AI 机器人组团分工、运动员/裁判员物理隔离并串行 `git pull / push` 接力开发，请点击查阅专门指南 👉 **[《多 AI 角色组团协同开发指南（角色专用插件与安装）》](./README_TEAM.md)**。

---

## 三、具体会在项目中发生什么？（`_sdlc/` 目录结构）

当你对某个新项目或存量老项目启用本插件后，AI 会在先向你询问确认基础信息的前提下，在项目根目录建立并持续维护如下极简 **`_sdlc/`** 目录（老项目也支持不搬动原文件、仅通过 `_ref.md` 原位引用接入）：

```text
../.WorkTree/<你的项目目录名>/<TaskID>/      # 【启用 Git 时】项目同级 Task 隔离开发 worktree（合并回版本分支后即刻删除）
<你的项目根目录>/
└── _sdlc/
    ├── README.md                            # 【唯一事实源】项目画像、Git 开发分支、原型目录与域名前缀、子项目矩阵、环境与IP清单、托管模式
    ├── manifest.json                        # 【机器门禁配置】极简配置（基准版本 / 活跃端 / full 保护路径 / 冻结路径 / git / designPreview / environments）
    │
    ├── scrum/                               # 1. 迭代管理（本地模式结构如下；若选 Outline 云端模式则仅放一个 _ref.md）
    │   ├── README.md                        #    迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       #    未排期需求池 ({短码}-BL-0001)
    │   ├── sprint0.1.0.md                   #    当前活跃迭代（纯数字 {x.y.z}，固定 8 列含 4 态类型，任务 ID 终身锁定）
    │   └── completed/                       #    已上线历史迭代归档
    │
    ├── design/                              # 2. 产品原型与流程图（100% 兼容 file:// 本地双击直开，零后端依赖）
    │   └── <前端子项目>/
    │       ├── index.html                   #    完整功能基线 + 增量静态交互原型（高复杂功能局部容器内就近跳 ./flow-*.html）
    │       └── flow-checkout.html           #    （默认免出，高复杂拓扑按需）业务流程图 HTML（原位返回 ./index.html#checkout）
    │
    └── deploy/                              # 3. 部署管理（仅分 db 数据脚本 + infra 基础设施两块）
        ├── db/<db_id>/                      #    默认 main/（无数据库项目设为 none 不建此目录）
        │   ├── full/                        #    已上线生产全量基线（full_01_DDL.sql + full_02_Seed_{env}.sql，研发期禁改）
        │   └── delta/0.1.0/                 #    本迭代增量脚本（01_DDL / 通用或分环境 02_Seed / 03_Data）
        └── infra/
            ├── dockerfiles/                 #    跨环境共用镜像构建：<子项目>.Dockerfile
            ├── local/                       #    （按需）本地开发联调编排（如 docker-compose.yml）
            ├── dev/                         #    （按实际拥有环境建，不一定有全套）开发环境部署脚本与配置
            ├── test/                        #    （按需）测试环境部署脚本与配置
            ├── uat/                         #    （按需）UAT 验收环境部署脚本与配置
            └── prd/                         #    生产环境部署配置（如 K8s 清单，按需启用 full/ + delta/{x.y.z}/ 双轨）
```

---

## 四、具体怎样用？（支持「使用命令」与「AI 聊天」两种方式）

安装插件后，你可以直接用**自然语言跟 AI 聊天**（AI 会按需自动匹配对应技能与子智能体），也可以**输入命令显式触发**。

> **四端命令写法对照**（以 `gzdc-sdlc-init` 为例）：
> - **Antigravity**：`/gzdc-sdlc-init`
> - **Claude Code**：`/gzdc-sdlc-claude:gzdc-sdlc-init`
> - **OpenAI Codex**：`$gzdc-sdlc-init`
> - **Qwen Code**：`/gzdc-sdlc-init`

| 研发阶段 | 使用命令（显式调用） | AI 聊天（自然语言对话示例） | AI 会自动执行什么？ |
| :--- | :--- | :--- | :--- |
| **1. 项目初始化 / 老项目接入** | `/gzdc-sdlc-init` | `按 gzdc-sdlc 规范初始化或接入当前项目的 _sdlc 目录` | 只读盘点代码库与本地 Git 分支（老项目自动唤起 `gzdc-project-onboarder`），向你确认是否启用 Git 及选定开发分支 `devBranch`、项目短码、子项目、本机 Web Server 目录与域名前缀、实际环境（如 `dev+prd` 或 `uat+prd`）及对应 IP 地址、Scrum 选本地或 Outline、老资产接入模式，确认后落盘 `_sdlc/`。 |
| **2. 产品原型与按需流程图先行** | `/gzdc-sdlc-design` | `帮我先设计后台退款管理页的交互原型（命中高复杂拓扑时附流程图）` | 在 `_sdlc/design/<子项目>/` 先补齐完整存量基线再叠加增量 `index.html`（`file://` 直开），自动覆盖拷贝至本机 Web Server 目录并拼接域名前缀预览网址发给用户（既有页明确小改告知网址直通，新功能/新页/大幅改版等用户确认）；高复杂拓扑按需生成就近挂载且原位回跳的 `flow-*.html` 并回填至 Sprint 条目。 |
| **3. 录入条目与 `.WorkTree` 单任务开发** | `/gzdc-sdlc-scrum 帮我加个按手机号导出订单的功能` | `帮我添加并实现一个按手机号导出订单的功能` | 从开发分支切出 `{x.y.z}` 版本分支，按 `✨ 需求 / 🐛 缺陷 / 🔧 优化 / 🛡️ 安全` 在 `sprint{x.y.z}` 锁死第 8 列「实施详情」，在项目同级 `../.WorkTree` 建该 Task 的 worktree 完成开发自测，合并回本地 `{x.y.z}` 分支后自动删除 worktree。 |
| **4. 整 Sprint `.WorkTree` 连续自治开发** | `/gzdc-sdlc-scrum 开始开发当前 sprint` | `开始把当前 sprint 里的所有待办任务开发完` | 全量预检补齐未决「实施详情」与 UI 原型；敲定后从开发分支切出 `{x.y.z}`，按依赖顺序为各 Task 在 `../.WorkTree` 隔离开发、逐个合并回本地 `{x.y.z}` 并清理 worktree，途中零追问。 |
| **5. 数据库与部署配置变更** | `/gzdc-sdlc-db`<br/>`/gzdc-sdlc-infra` | `给订单表加个退款状态字段，并更新本地 docker-compose` | 严格保护生产 `full/` 基线不被误改，在 `deploy/db/<db_id>/delta/{x.y.z}/` 与 `deploy/infra/<env>/` 下按规范维护增量 SQL 与环境配置。 |
| **6. 本地 Scrum 迁移至 Outline** | `/gzdc-sdlc-migrate-outline` | `把当前项目本地的 _sdlc/scrum 迁移到 Outline 知识库` | 自动配置本地 git-ignored MCP 凭证，将本地 `scrum/` 全部页面与历史归档无损迁入 Outline，核验一致后切换为 `_sdlc/scrum/_ref.md` 云端模式。 |
| **7. 存量数据核查与多环境部署** | `/gzdc-sdlc-ops` | `检查当前版本 DB 改动对目标库真实存量数据的影响，并部署到 Dev（或 UAT / Prd）` | 先对比 `delta/{x.y.z}/` 与目标库真实存量数据（需补 `03_Data` 则回 `.WorkTree` 更新），`local / dev / uat` 免确认自动部署，`prd` 经用户确认后执行。 |
| **8. 提交前审计、实测/冒烟与缺陷闭环** | `@gzdc-deliverable-auditor`<br/>`/gzdc-sdlc-qa` | `对当前已部署任务执行独立 git diff 审查与实测（或对 UAT/Prd 做 Smoke Test）` | 只读核查 `_sdlc/` 三域完整性与 `git diff`；不出冗余报告，无问题置为 `✅ 通过`，发现问题直接在 `sprint{x.y.z}` 新增 `🐛 缺陷` 任务（严重置原任务 `❌ 未通过`，小问题置 `✅ 通过`）并闭环修复。 |
| **9. 发版把关与上线归档合流** | `/gzdc-sdlc-archive` *(守门核验：`@gzdc-release-gatekeeper`)* | - 发版前：`帮我做一下当前版本的发版前把关`<br/>- 上线后：`当前版本已正式上线，请执行发版收口归档` | 发版前输出 `GO / NO-GO` 清单（确保全量上线条目均为 `✅ 通过` 且无 `❌ 未通过`）；确认上线后自动完成：① `delta/` 合流进 `full/` → ② 迁出延期任务并归档当前 Sprint → ③ 开启下一版本 `sprint{next}` → ④（启用 Git 时）将 `{x.y.z}` 合并回 `devBranch`、打 `{x.y.z}` Tag、推送远端开发分支并删除本地 `{x.y.z}` 分支。 |

> 想深入了解内部 8 条核心铁律、9 个 Skills、3 个专职 Subagents 与 4 个 Hook 脚本的设计细节，可查阅各平台目录下的全景文档：
> [Antigravity 全景文档](./gzdc-sdlc-antigravity/_doc/README.md) · [Claude Code 全景文档](./gzdc-sdlc-claude/_doc/README.md) · [OpenAI Codex 全景文档](./gzdc-sdlc-codex/_doc/README.md) · [Qwen Code 全景文档](./gzdc-sdlc-qwen/_doc/README.md)

---

## 五、怎样安装？（个人全栈版 · 支持 GitHub 与 Gitee 双源）

> **前置环境**：本机已安装 **Python 3.9+**（安全门禁脚本仅使用 Python 标准库，零第三方依赖）。
> *(多 AI 角色组团专用插件的安装方式请见 **[`README_TEAM.md`](./README_TEAM.md)**。)*

根据你正在使用的 AI 工具与网络环境，复制对应的一条终端命令执行即可完成全局安装：

### 1. Google Antigravity（[`gzdc-sdlc-antigravity`](./gzdc-sdlc-antigravity/README.md)）

- **从 GitHub 安装**：
  ```bash
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-antigravity
  ```
- **从 Gitee（国内镜像）安装** *(注：`agy plugin install <URL>` 目前官方仅支持 `github.com` 域名，Gitee 源请用以下单行命令，安装后自动清理临时目录)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/gzdc-sdlc-antigravity && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：`agy plugin list`（查看） · `agy plugin disable/enable gzdc-sdlc-antigravity`（停用/启用） · `agy plugin uninstall gzdc-sdlc-antigravity`（卸载）

---

### 2. Claude Code（[`gzdc-sdlc-claude`](./gzdc-sdlc-claude/README.md)）

- **从 GitHub 安装**：
  ```bash
  claude plugin marketplace add jackyaiwu/jw-ai-plugins && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  claude plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
  ```
  *(若已在 Claude Code 交互界面内，也可依次输入 `/plugin marketplace add <上方源地址>` 与 `/plugin install gzdc-sdlc-claude@jw-ai-plugins`。)*
- **日常管理**：`claude plugin list`（查看） · `claude plugin uninstall gzdc-sdlc-claude`（卸载）

---

### 3. OpenAI Codex（[`gzdc-sdlc-codex`](./gzdc-sdlc-codex/README.md)）

- **从 GitHub 安装**：
  ```bash
  codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
  ```
- **日常管理**：`codex plugin list`（查看） · `codex plugin marketplace upgrade`（更新） · `codex plugin remove gzdc-sdlc-codex@jw-ai-plugins`（卸载）

---

### 4. Qwen Code（[`gzdc-sdlc-qwen`](./gzdc-sdlc-qwen/README.md)）

- **从 GitHub 安装**：
  ```bash
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-qwen && rm -rf /tmp/jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-qwen && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：交互界面内输入 `/extensions`（查看管理） · `qwen extensions disable/enable gzdc-sdlc-qwen`（停用/启用） · `qwen extensions uninstall gzdc-sdlc-qwen`（卸载）

---

## 开源协议与维护指引

- 本项目基于 [MIT License](./LICENSE) 开源。
- 多 AI 角色组团协同方案与角色专用插件安装请查阅 [README_TEAM.md](./README_TEAM.md)。
- 参与插件开发、构建产物或运行单元测试，请查阅 [CONTRIBUTING.md](./CONTRIBUTING.md)。
