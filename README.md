# jw-ai-plugins — `GZDC SDLC`

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Version: 2.2.0](https://img.shields.io/badge/Version-2.2.0-0F766E.svg)](./CHANGELOG.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)

一套同时适配 **Google Antigravity (`agy`)**、**Claude Code (`claude`)**、**OpenAI Codex (`codex`)** 与 **Qwen Code (`qwen`)** 四大 AI 编程工具的极简研发全生命周期治理（SDLC）插件体系——既支持 **单人全栈开发（Solo）**，也原生提供 **1 Human PO + 3 Agents（`TechLead` / `Developer` / `QaOps`）** 运动员/裁判员物理隔离的多智能体协同版本。

---

## 一、这个插件主要做什么？

在 AI 辅助编程中，需求散落在聊天记录里、UI 没确认就盲写前端代码、数据库与生产部署脚本缺少增量基线、以及多 Agent 协作时“裁判下场改代码”职责越界，是最容易导致返工与线上事故的痛点。

**`GZDC SDLC` 为你的 AI 编程工具统一了「产品原型、迭代管理、部署管理」三大核心交付标准**：

1. **统一迭代管理标准（Task-First 固定 7 列 · 六态闭环）**：
   - 规定改代码前必须先在当前迭代（`sprint{x.y.z}`）落盘任务并锁死无歧义的第 7 列「实施详情」（支持本地 Markdown 或团队 [Outline](https://github.com/outline/outline) 云端知识库双后端）；
   - 任务采用固定 6 态流转：`📥 待排期`（仅 Backlog）→ `⚪ 待开始` → `🟡 进行中` → `🔵 待验收`（开发自测全绿提测态）→ `✅ 已完成`（独立验收通过）→ `🟢 已上线`。
2. **统一产品原型标准（纯 HTML 离线直开先行）**：
   - 涉及界面或复杂业务流变更时，AI 先产出 100% 兼容浏览器 `file://` 本地双击直开的单文件交互原型（`index.html`）与双向跳转流程图（`flow-*.html`），经预览拍板后再动业务代码。
3. **统一部署管理标准（DB 与分环境 Infra 双轨基线）**：
   - 将数据库脚本（`01_DDL` / `02_Seed` / `03_Data`）与容器/K8s 基础设施按环境规范归口为 `full/`（已上线生产基线）与 `delta/{x.y.z}/`（当前迭代增量）双轨演进，上线后一键合流归档。
4. **内置硬门禁与非启用项目零打扰**：
   - **普通项目零干扰**：全局安装后，在没有 `_sdlc/` 目录的项目中自动静默待命，绝不影响日常随意提问与写码。
   - **底层安全拦截**：自动保护 `inactive` 冻结子项目（禁止偷读与修改）、禁止研发期误改 `full/` 生产基线、防止 `_ref.md` 外部引用目录双写，并自动拦截 `rm -rf`、`DROP`、`TRUNCATE`、`kubectl delete`、`git push --force` 等高危命令。

---

## 二、16 个插件包全景矩阵（单人 Solo vs 团队 1 PO + 3 Agents）

本仓库由同一套核心规范（`core/gzdc-sdlc/`）预构建出 **4 种角色模式 × 4 大 CLI 平台 = 16 个即装即用插件包**：

| 角色系列 | 适用场景 / 推荐 CLI 选型 | 内置组件（最小权限裁剪） | Antigravity (`agy`) | Claude Code (`claude`) | OpenAI Codex (`codex`) | Qwen Code (`qwen`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Solo`**<br/>*(单兵全栈)* | 1 人 + AI 包办需求、原型、开发、自测与发版归档 | **8 Skills + 3 Subagents**<br/>*(全套完整能力)* | [`gzdc-sdlc-antigravity`](./gzdc-sdlc-antigravity/README.md) | [`gzdc-sdlc-claude`](./gzdc-sdlc-claude/README.md) | [`gzdc-sdlc-codex`](./gzdc-sdlc-codex/README.md) | [`gzdc-sdlc-qwen`](./gzdc-sdlc-qwen/README.md) |
| **`TechLead`**<br/>*(`@Tech-Lead`)* | **Agent 1（总控与大脑：PM + 架构师）**<br/>推荐 `agy`（长上下文理解与规划） | **5 Skills + 3 Subagents**<br/>`init` · `migrate-outline` · `design` · `scrum` · `archive` | [`gzdc-sdlc-TechLead-antigravity`](./gzdc-sdlc-TechLead-antigravity/README.md) | [`gzdc-sdlc-TechLead-claude`](./gzdc-sdlc-TechLead-claude/README.md) | [`gzdc-sdlc-TechLead-codex`](./gzdc-sdlc-TechLead-codex/README.md) | [`gzdc-sdlc-TechLead-qwen`](./gzdc-sdlc-TechLead-qwen/README.md) |
| **`Developer`**<br/>*(`@Developer`)* | **Agent 2（实现与自测：全栈开发 + 单测）**<br/>推荐 `agy` / `codex` / `claude` / `qwen` | **3 Skills + 1 Subagent**<br/>`scrum` · `db` · `infra` + `deliverable-auditor` | [`gzdc-sdlc-Developer-antigravity`](./gzdc-sdlc-Developer-antigravity/README.md) | [`gzdc-sdlc-Developer-claude`](./gzdc-sdlc-Developer-claude/README.md) | [`gzdc-sdlc-Developer-codex`](./gzdc-sdlc-Developer-codex/README.md) | [`gzdc-sdlc-Developer-qwen`](./gzdc-sdlc-Developer-qwen/README.md) |
| **`QaOps`**<br/>*(`@QA-Ops`)* | **Agent 3（守门与验证：审查 + 测试 + 测试服部署）**<br/>推荐 `codex`（与开发异构交叉挑刺） | **1 Skill + 2 Subagents**<br/>`qa` + `deliverable-auditor` · `release-gatekeeper` | [`gzdc-sdlc-QaOps-antigravity`](./gzdc-sdlc-QaOps-antigravity/README.md) | [`gzdc-sdlc-QaOps-claude`](./gzdc-sdlc-QaOps-claude/README.md) | [`gzdc-sdlc-QaOps-codex`](./gzdc-sdlc-QaOps-codex/README.md) | [`gzdc-sdlc-QaOps-qwen`](./gzdc-sdlc-QaOps-qwen/README.md) |

### 团队 1 Human PO + 3 Agents 串行接力与物理隔离机制

遵循**「共享上下文且无利益冲突的岗位合并，存在运动员/裁判员冲突或生产高危权限的岗位隔离」**原则，3 个独立 Agent（如飞书群 3 个机器人角色）按 **`git pull` → 执行本角色职责 → `git commit & git push` → 通知下一角色** 串行接力，零文件覆盖冲突：

| 群内成员 | 合并岗位定位 | 核心职责与六态流转 | Python Hook 物理硬门禁（代码级防越权） |
| :--- | :--- | :--- | :--- |
| **人类 (你)**<br/>`Product Owner` | 产品负责人 / 业务决策人 | **掌舵与拍板**：决定做什么、确认原型与技术方案取舍、终验测试环境效果、批准合入主干与正式上线 | 人类最高审批权 |
| **`@Tech-Lead`**<br/>`TechLead` 插件 | 项目统筹 (PM) + 系统架构师 (Architect) | **对齐、设计与调度**：`git pull` → 对接 PO 澄清需求、设计 `_sdlc/design/` HTML 原型、在 `sprint{x.y.z}` 锁死第 7 列「实施详情」（置为 `⚪ 待开始`）→ `git push` 派单；获 PO 批准上线后执行 `archive` 收口 | **禁止修改业务源码与单元测试**（仅允许写 `_sdlc/` 治理契约、原型与初始化配置，强制通过任务契约派单给 `@Developer`） |
| **`@Developer`**<br/>`Developer` 插件 | 全栈程序员 + 单元测试编写者 | **编码与本地自测**：`git pull` → 按已锁定契约编写业务代码、单测与 `deploy/**/delta/` 增量脚本（`🟡 进行中`）→ 本地编译/Lint/单测全绿 + `auditor` 自检 → 置为 **`🔵 待验收`** → `git push` 提测 | **禁止篡改 `_sdlc/design/` 原型、`manifest.json`、`_sdlc/README.md`、`full/` 基线及执行 `prd` 部署**；契约有歧义必须打回 `@Tech-Lead`，严禁越权自评为 `✅ 已完成` |
| **`@QA-Ops`**<br/>`QaOps` 插件 | Code Reviewer + 测试工程师 + 测试服部署员 | **独立审查与实测**：`git pull` → 独立挑刺审查 `git diff` + 部署 `dev`/`local` 测试服跑真实功能/接口/回归验证 → 通过改 **`✅ 已完成`**（未通过退回 `🟡 进行中`）→ `git push` 并出具**二合一验收报告** | **业务源码、单测、`design/`、`deploy/`（含 Shell 重定向/`sed -i`）全局强制只读**（仅允许更新 `sprint*.md` 验收状态，彻底杜绝裁判下场替开发改 Bug）；禁止触碰 `prd` 生产部署 |

---

## 三、具体会在项目中发生什么？（`_sdlc/` 统一目录结构）

无论是单人 Solo 还是 3 Agents 协同，项目根目录均共享维护如下极简 **`_sdlc/`** 三域结构（存量老项目亦支持不搬动原文件、仅通过 `_ref.md` 原位引用接入）：

```text
<你的项目根目录>/
└── _sdlc/
    ├── README.md                            # 【唯一事实源】项目画像、子项目矩阵(active/inactive)、环境清单、托管模式
    ├── manifest.json                        # 【机器门禁配置】仅 4 个字段（基准版本 / 活跃端 / full 保护路径 / 冻结路径）
    │
    ├── scrum/                               # 1. 迭代管理（本地模式结构如下；若选 Outline 云端模式则仅放一个 _ref.md）
    │   ├── README.md                        #    迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       #    未排期需求池 ({短码}-BL-0001，状态 📥 待排期)
    │   ├── sprint0.1.0.md                   #    当前活跃迭代（纯数字 {x.y.z}，固定 7 列，含 🔵 待验收 6 态流转）
    │   └── completed/                       #    已上线历史迭代归档
    │
    ├── design/                              # 2. 产品原型与流程图（100% 兼容 file:// 本地双击直开，零后端依赖）
    │   └── <前端子项目>/
    │       ├── index.html                   #    单文件内联静态交互原型（复杂流程处带链接跳 ./flow-*.html）
    │       └── flow-checkout.html           #    （按需）可视化业务流程图 HTML（顶部带 ← 返回 ./index.html）
    │
    └── deploy/                              # 3. 部署管理（仅分 db 数据脚本 + infra 基础设施两块）
        ├── db/<db_id>/                      #    默认 main/（无数据库项目设为 none 不建此目录）
        │   ├── full/                        #    已上线生产全量基线（full_01_DDL.sql + full_02_Seed_{env}.sql，研发期禁改）
        │   └── delta/0.1.0/                 #    本迭代增量脚本（01_DDL / 通用或分环境 02_Seed / 03_Data）
        └── infra/
            ├── dockerfiles/                 #    跨环境共用镜像构建：<子项目>.Dockerfile
            ├── local/                       #    本地开发联调编排（如 docker-compose.yml）
            ├── dev/                         #    测试环境部署脚本与配置
            └── prd/                         #    生产环境部署配置（如 K8s 清单，按需启用 full/ + delta/{x.y.z}/ 双轨）
```

---

## 四、具体怎样用？（支持「使用命令」与「AI 聊天」两种方式）

> **四端命令写法对照**（以 `gzdc-sdlc-init` 为例）：
> - **Antigravity**：`/gzdc-sdlc-init`
> - **Claude Code**：`/<插件清单名>:gzdc-sdlc-init`（如 `/gzdc-sdlc-claude:gzdc-sdlc-init` 或 `/gzdc-sdlc-techlead-claude:gzdc-sdlc-init`）
> - **OpenAI Codex**：`$gzdc-sdlc-init`
> - **Qwen Code**：`/gzdc-sdlc-init`

| 研发阶段 | 适用角色 | 使用命令（显式调用） | AI 聊天（自然语言对话示例） | AI 会自动执行什么？ |
| :--- | :--- | :--- | :--- | :--- |
| **1. 项目初始化 / 老项目接入** | `Solo` / `TechLead` | `/gzdc-sdlc-init` | `按 gzdc-sdlc 规范初始化或接入当前项目的 _sdlc 目录` | 只读盘点代码库（老项目唤起 `gzdc-project-onboarder`），确认短码、子项目、环境、本地/Outline Scrum 及老资产迁移或 `_ref.md` 模式后落盘 `_sdlc/`。 |
| **2. 产品原型与流程图先行** | `Solo` / `TechLead` | `/gzdc-sdlc-design` | `帮我先设计后台退款管理页的交互原型和审批流程图` | 生成 100% 兼容 `file://` 双击直开的 `index.html` 与双向跳转 `flow-*.html`，确认后回填至 Sprint 任务单。 |
| **3. 需求拆单与锁死实施详情** | `Solo` / `TechLead` | `/gzdc-sdlc-scrum` | `先 git pull，拆解本迭代需求并锁死实施详情后 git push 派单` | 在活跃 `sprint{x.y.z}` 登记任务，问清细节以锁死第 7 列「实施详情」（置为 `⚪ 待开始`），推送远端派单（Solo 模式可直接连续编码）。 |
| **4. 领单编码、DB/Infra 演进与提测** | `Solo` / `Developer` | `/gzdc-sdlc-scrum`<br/>`/gzdc-sdlc-db`<br/>`/gzdc-sdlc-infra` | `先 git pull，按已锁定的实施详情完成代码、增量 SQL 与单测，自测后置为 🔵 待验收并 git push` | 保护 `full/` 基线，在工作分支完成业务代码、单测与 `delta/{x.y.z}/` 脚本，自测全绿后将状态更新为 `🔵 待验收` 并推送提测。 |
| **5. 本地 Scrum 迁移至 Outline** | `Solo` / `TechLead` | `/gzdc-sdlc-migrate-outline` | `把当前项目本地的 _sdlc/scrum 迁移到 Outline 知识库` | 配置本地 git-ignored MCP 凭证，将本地 `scrum/` 全量无损迁入 Outline 并切换为 `_sdlc/scrum/_ref.md`。 |
| **6. 提交/提测前交付物自检** | 全部角色 | `@gzdc-deliverable-auditor` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 唤起只读审计 Subagent，核查双源版本一致性、冻结端零触碰、Sprint 6 态同步、HTML 原型离线可用性、`full/` 基线与密钥脱敏。 |
| **7. 独立审查、测试服实测与二合一报告** | `Solo` / `QaOps` | `/gzdc-sdlc-qa` | `先 git pull，对 🔵 待验收 任务做独立审查并部署测试服实测，更新状态 git push 后出二合一验收报告` | 独立挑刺审查 `git diff` + 按 `infra/dev` 部署测试环境跑真实功能/接口/回归测试，通过改 `✅ 已完成`（否则退回 `🟡 进行中`），输出二合一验收报告。 |
| **8. 发版把关与上线三步收口** | `Solo` / `TechLead` | `/gzdc-sdlc-archive`<br/>*(`@gzdc-release-gatekeeper`)* | `人类 PO 已确认当前版本正式上线，请先 git pull，执行发版收口归档并 git push` | 发版前输出 `GO / NO-GO`；确认上线后自动完成：① `delta/` 合流进 `full/` → ② 迁出延期任务归档当前 Sprint → ③ 开启下一版本 `sprint{next}` 并终审。 |

> 想深入了解内部 7 条核心铁律、8 个 SOP Skills、3 个专职 Subagents 与 4 个多端多角色 Hook 脚本的设计细节，可查阅四端全景设计文档：
> [Antigravity 全景文档](./gzdc-sdlc-antigravity/_doc/README.md) · [Claude Code 全景文档](./gzdc-sdlc-claude/_doc/README.md) · [OpenAI Codex 全景文档](./gzdc-sdlc-codex/_doc/README.md) · [Qwen Code 全景文档](./gzdc-sdlc-qwen/_doc/README.md)

---

## 五、怎样安装？（四平台 × 四角色全矩阵 · 支持 GitHub 与 Gitee 双源）

> **前置环境**：本机已安装 **Python 3.9+**（安全门禁脚本仅使用 Python 标准库，零第三方依赖）。
>
> **互斥启用提醒**：**同一个 CLI 实例 / 机器人运行环境内请仅安装启用一个角色插件**（个人开发装 `Solo` 全能版；多 Agent 协作时，为 `@Tech-Lead`、`@Developer`、`@QA-Ops` 三个机器人各自对应的 CLI 实例分别安装对应的单一角色包，请勿在同一实例同时启用多个角色包。若已安装 `Solo` 包，也可通过环境变量 `GZDC_SDLC_ROLE=tech-lead|developer|qa-ops` 临时切换角色门禁）。

---

### 1. Google Antigravity（`agy`）

按所需角色复制对应的一条命令执行（下表列出 4 个角色目录名与插件清单名对照）：

| 适用角色 | 仓库子目录名 (`<DIR>`) | 安装后插件清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **单人全栈 (`Solo`)** | `gzdc-sdlc-antigravity` | `gzdc-sdlc-antigravity` |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-antigravity` | `gzdc-sdlc-techlead-antigravity` |
| **`@Developer`** | `gzdc-sdlc-Developer-antigravity` | `gzdc-sdlc-developer-antigravity` |
| **`@QA-Ops`** | `gzdc-sdlc-QaOps-antigravity` | `gzdc-sdlc-qaops-antigravity` |

- **从 GitHub 一键安装**（按角色四选一执行）：
  ```bash
  # [单人全栈 Solo]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-antigravity

  # [团队角色 @Tech-Lead]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-TechLead-antigravity

  # [团队角色 @Developer]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-Developer-antigravity

  # [团队角色 @QA-Ops]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-QaOps-antigravity
  ```
- **从 Gitee（国内镜像）安装** *(将下方 `<DIR>` 替换为上表对应目录名，如 `gzdc-sdlc-TechLead-antigravity`)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/<DIR> && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：`agy plugin list`（查看） · `agy plugin disable/enable <NAME>`（停用/启用） · `agy plugin uninstall <NAME>`（卸载）

---

### 2. Claude Code（`claude`）

本仓库根目录 `.claude-plugin/marketplace.json` 已同时注册全部 4 个角色插件，添加一次源即可按角色选装：

- **第 1 步：添加插件源（GitHub 或 Gitee 二选一）**：
  ```bash
  # GitHub 源
  claude plugin marketplace add jackyaiwu/jw-ai-plugins

  # 或 Gitee 国内镜像源
  claude plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git
  ```
- **第 2 步：按角色安装插件（四选一）**：
  ```bash
  # [单人全栈 Solo]
  claude plugin install gzdc-sdlc-claude@jw-ai-plugins

  # [团队角色 @Tech-Lead]
  claude plugin install gzdc-sdlc-techlead-claude@jw-ai-plugins

  # [团队角色 @Developer]
  claude plugin install gzdc-sdlc-developer-claude@jw-ai-plugins

  # [团队角色 @QA-Ops]
  claude plugin install gzdc-sdlc-qaops-claude@jw-ai-plugins
  ```
  *(若在 Claude Code 交互界面内，也可输入 `/plugin marketplace add <源地址>` 与 `/plugin install <上方插件名>@jw-ai-plugins`。)*
- **日常管理**：`claude plugin list`（查看） · `claude plugin uninstall <插件名>`（卸载）

---

### 3. OpenAI Codex（`codex`）

本仓库 `.agents/plugins/marketplace.json` 已同时注册全部 4 个角色插件，添加一次源即可按角色选装：

- **第 1 步：添加插件源（GitHub 或 Gitee 二选一）**：
  ```bash
  # GitHub 源
  codex plugin marketplace add jackyaiwu/jw-ai-plugins

  # 或 Gitee 国内镜像源
  codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git
  ```
- **第 2 步：按角色安装插件（四选一）**：
  ```bash
  # [单人全栈 Solo]
  codex plugin add gzdc-sdlc-codex@jw-ai-plugins

  # [团队角色 @Tech-Lead]
  codex plugin add gzdc-sdlc-techlead-codex@jw-ai-plugins

  # [团队角色 @Developer]
  codex plugin add gzdc-sdlc-developer-codex@jw-ai-plugins

  # [团队角色 @QA-Ops]
  codex plugin add gzdc-sdlc-qaops-codex@jw-ai-plugins
  ```
- **日常管理**：`codex plugin list`（查看） · `codex plugin marketplace upgrade`（更新） · `codex plugin remove <插件名>@jw-ai-plugins`（卸载）

---

### 4. Qwen Code（`qwen`）

`qwen extensions install` 会将目标扩展完整独立拷贝至 `~/.qwen/extensions/<NAME>/`（安装后自动清理临时目录不影响使用）：

| 适用角色 | 仓库子目录名 (`<DIR>`) | 安装后扩展清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **单人全栈 (`Solo`)** | `gzdc-sdlc-qwen` | `gzdc-sdlc-qwen` |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-qwen` | `gzdc-sdlc-techlead-qwen` |
| **`@Developer`** | `gzdc-sdlc-Developer-qwen` | `gzdc-sdlc-developer-qwen` |
| **`@QA-Ops`** | `gzdc-sdlc-QaOps-qwen` | `gzdc-sdlc-qaops-qwen` |

- **从 GitHub 一键安装**（按角色四选一执行）：
  ```bash
  # [单人全栈 Solo]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-qwen && rm -rf /tmp/jw-ai-plugins

  # [团队角色 @Tech-Lead]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-TechLead-qwen && rm -rf /tmp/jw-ai-plugins

  # [团队角色 @Developer]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-Developer-qwen && rm -rf /tmp/jw-ai-plugins

  # [团队角色 @QA-Ops]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-QaOps-qwen && rm -rf /tmp/jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装** *(将下方 `<DIR>` 替换为上表对应目录名，如 `gzdc-sdlc-qwen` 或 `gzdc-sdlc-QaOps-qwen`)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/<DIR> && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：在交互会话内输入 `/extensions`（或 `/extensions list`）查看管理 · `qwen extensions disable/enable <NAME>`（停用/启用） · `qwen extensions uninstall <NAME>`（卸载）

---

## 开源协议与维护指引

- 本项目基于 [MIT License](./LICENSE) 开源。
- 参与插件开发、构建四端四角色（16 个目标目录）产物或运行单元测试，请查阅 [CONTRIBUTING.md](./CONTRIBUTING.md)。
