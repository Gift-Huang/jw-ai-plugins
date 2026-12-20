---
name: gzdc-sdlc-init
description: >-
  Initialize or onboard a single-project or multi-subproject workspace into the ultra-lean 3-domain _sdlc/
  directory (_sdlc/README.md, minimal manifest.json, scrum/, design/, deploy/). Always inspects first and
  asks the user to confirm uncertain metadata (project name, 3-letter projectCode, subprojects, version, DB/envs),
  whether Scrum uses Outline (https://github.com/outline/outline via MCP) or local _sdlc/scrum/ markdown files,
  and for existing brownfield projects, whether to migrate legacy assets into _sdlc/ or use _ref.md pointers.
  Use when a workspace has no _sdlc/ directory yet and the user asks to initialize or adopt gzdc-sdlc.
---

# GZDC SDLC 初始化与存量接入 (`gzdc-sdlc-init`)

用于将任意单体（源码在根目录 `.`）或多子项目（Monorepo）仓库接入极简 `_sdlc/` 体系（仅含 `README.md`、极简 `manifest.json` 及 `scrum/`、`design/`、`deploy/` 三大目录）。

> **核心前置铁律（先问清楚再落盘）**：**严禁盲猜参数、擅自决定 Scrum 托管位置或老项目接入方式直接写文件**。任何用户在当前对话中未明确指定、或无法从仓库 100% 确定的事项，**必须先集中向用户询问确认（优先调用提问工具或输出清晰编号清单集中向用户确认，附上自动推断的推荐值），拿到明确答复后再执行创建或迁移**。

---

## 第 1 步：只读盘点与项目类型判定（零文件写入）

先只读检查当前工作区的目录结构、**Git 仓库与分支状态**及 MCP 环境，区分两种场景：
- **Git 状态盘点（必做）**：只读执行 `git rev-parse --is-inside-work-tree` 与 `git branch --format="%(refname:short)"`，识别属于以下哪种情况：① 尚未初始化 Git；② 仅有 1 个本地分支；③ 存在多个本地分支（同时记录当前分支与是否配置 remote）。
- **全新项目（Greenfield）**：尚无既有业务源码或存量 `db/`、`deploy/`、`k8s/`、`design/` 目录。
- **已有项目（Brownfield）**：已有业务源码、存量数据库脚本、Dockerfile / Compose / K8s 清单、静态 HTML 原型或本地旧计划文档。
  - **对已有项目**：先调用专职 Subagent **`gzdc-project-onboarder`** 的 **`discover`（只读盘点）模式**，扫描现有子项目（含 `inactive` 冻结目录）、推断版本号、盘点 Git 分支状态、定位存量 `scrum / design / db / infra` 资产以及引用这些旧路径的构建/部署脚本清单。**此阶段严禁创建或移动任何文件。**
- 同时留意当前会话是否已挂载可用的 **`outline` MCP Server**（以便在下一步给用户提供精准提示）。

---

## 第 2 步：集中向用户询问确认不确定项

结合盘点结果，将用户未明确指定的事项一次性向用户确认（已推断出的值标为推荐默认项）：

1. **Git 仓库与开发基准分支（自动推荐 + 必请用户确认）**：
   - **无 Git 仓库**：询问用户是否要执行 `git init` 以及是否需要切出专门分支（推荐 `dev`）作为开发分支；**若用户不需要启用 Git**（仅限单人同机 `solo` 模式；**多角色跨电脑/跨服务器协作模式必须启用 Git 且配置远端 `remote` 仓库，否则各角色机器间无法接力同步**），则记录 `git.enabled: false`，后续所有改动与归档均仅在本地文件修改，跳过所有 Git 操作。
   - **仅有 1 个本地分支**（如 `main`）：给出建议（直接使用 `main` 或切出新分支 `dev`），向用户确认开发基准分支。
   - **存在多个本地分支**：列出全部本地分支并**标明推荐分支**（优先推荐已有的 `dev` / `develop`，其次当前主干分支），向用户确认指定哪一个分支作为开发基准分支（`devBranch`）。
2. **项目名称与 3 字母短码（`projectCode`）**：如 `VoiceAI` -> `VAI`（用于终身锁定的任务 ID，严禁未经确认直接写 `PRJ`）。
3. **子项目清单与属性**：单体根项目（如 `app`，`path: "."`）还是多子项目？各子项目是否为活跃态（`active` / `inactive` 冻结）及是否包含前端界面（`has_ui: true/false`）？
4. **原型预览 Web Server（`designPreview` · 必问，确保用户一开始就能看到原型）**：
   - 询问用户是否配置原型在线预览 Web Server 目录（`remote` 远程服务器 `[用户名@]IP` + 目录 + 可选 `previewUrl`；`local` 本机目录 + 可选 `previewUrl`；或 `none` 仅本机打开），确认后同步写入 `_sdlc/manifest.json` 与 `_sdlc/README.md`。
5. **起始 / 当前基准版本号**：统一纯数字 `{x.y.z}`（全新项目推荐 `0.1.0`；已有项目推荐从 `git tag` 或存量 `delta/` 提取的版本号）。
6. **数据库实例与部署环境**：数据库实例名（推荐 `main`，无数据库项目确认设为 `none`）及环境列表（如 `local` 或 `local, dev, uat, prd`）。
7. **Scrum 敏捷计划托管方式（Outline 云端 vs 本地文件）**：
   - 询问用户是否使用 **Outline**（`https://github.com/outline/outline`，如团队自建 `https://outline.example.com`）管理 Scrum，还是使用**本地 `_sdlc/scrum/` 目录**；
   - **若用户选择使用 Outline**：
     - 若当前会话已挂载 `outline` MCP，向用户确认是否直接复用该实例，并确认目标存放路径（Collection / 父文档，如 `Personal › 项目 › <项目名>`）；
     - 若当前会话**尚未配置** `outline` MCP（或需连新实例），请用户提供 **Outline URL 地址**（如 `https://outline.example.com`）和 **API Token**（如 `ol_api_...`），以及目标存放路径。*(注：若初期选本地，后续也可随时通过 `/gzdc-sdlc-migrate-outline` 一键迁移至 Outline。)*
8. **【仅已有老项目必问】存量资产（`design / db / infra`）接入模式**（支持整体选择或按模块分别指定）：
   - **标准迁移模式（`migrate` -> `native`）**：将存量静态原型、DB 脚本、Dockerfile / Compose / K8s 配置按插件规范**物理迁移收敛至 `_sdlc/` 标准目录**，并同步更新全仓脚本与文档中的路径引用；
   - **原位引用模式（`external_ref` -> `_ref.md`）**：**不改动、不搬动原项目既有文件**，仅在 `_sdlc/` 对应模块节点放置 `_ref.md` 指针，并将外部 `full/` 基线登记至 `manifest.json` 受门禁保护。

---

## 第 3 步：按用户确认结果落地执行

### 3.0 落实 Git 仓库与开发基准分支配置
- **若用户选择不启用 Git**：不执行任何 Git 命令，在 `_sdlc/manifest.json` 中写入 `"git": { "enabled": false, "devBranch": "", "worktreeRoot": "" }`，并在 `_sdlc/README.md` 标明 Git 模式为 `disabled`。
- **若用户选择启用 Git**：
  - 如尚未初始化 Git，执行 `git init`；如需新建开发基准分支（如 `develop`），执行 `git checkout -b <devBranch>`（如已有分支则切换到该分支）；
  - 在 `_sdlc/manifest.json` 中写入 `"git": { "enabled": true, "devBranch": "<devBranch>", "worktreeRoot": "../.WorkTree" }`，并同步写入 `_sdlc/README.md`。

### 3.1 若 Scrum 选定为 Outline 模式：配置 MCP 与初始化云端标准文档树
1. **配置项目根目录 `.qwen/settings.json`（如尚未配置）**：
   - 将用户提供的 Outline URL 去掉末尾 `/` 并补齐 `/mcp`（如 `https://outline.example.com/mcp`），在项目根目录 `.qwen/settings.json` 中合并写入（保留已有其他配置与 `mcpServers`）：
     ```json
     {
       "mcpServers": {
         "outline": {
           "httpUrl": "https://<outline-domain>/mcp",
           "headers": {
             "Authorization": "Bearer <OUTLINE_API_TOKEN>"
           }
         }
       }
     }
     ```
   - **机密隔离硬红线**：检查项目根目录 `.gitignore`，若未忽略 `.qwen/` 或 `.qwen/settings.json`，**自动追加 `.qwen/settings.json` 至 `.gitignore`**（或执行 `qwen mcp add --transport http outline https://<outline-domain>/mcp --header "Authorization: Bearer <OUTLINE_API_TOKEN>"`）；严禁将 Token 写入 `_sdlc/` 下任何文件！
   - *(若本次是新写入 `.qwen/settings.json` 且当前会话尚未加载 `outline` MCP 工具，提示用户刷新或重开 Qwen Code 会话使 MCP 生效后回复“继续”，再执行下方云端建树。)*
2. **在 Outline 创建插件标准 Scrum 页面树**（遵循 Outline MCP 规范：`title` 独立传参、正文不以 `# ` 一级标题开头、表格页 `fullWidth: true`）：
   - 在目标项目文档下建 **`迭代管理`**（`icon: "🗂️"`, `fullWidth: true`，对标 `scrum_readme.md.tpl`）；
   - 在 `迭代管理` 下建 **`Backlog`**（`icon: "📋"`, `fullWidth: true`，固定 8 列含 4 态类型，初始态 `📥 待排期`）、活跃 **`sprint{x.y.z}`**（`icon: "🚀"`, `fullWidth: true`，纯数字版本号，固定 8 列含 4 态类型）与 **`completed`**（`icon: "🏁"`）归档目录（若已有老项目含旧本地计划文档，直接迁入对应 Outline 页面）。
3. **本地仅写 `_sdlc/scrum/_ref.md`**：
   - 本地 `_sdlc/scrum/` 下**不创建** `README.md`、`backlog.md`、`sprint*.md` 或 `completed/`，仅按 `resources/scrum_outline_ref.md.tpl` 写入唯一一个 **`_sdlc/scrum/_ref.md`**（记录 `迭代管理`、`Backlog`、活跃 `sprint{x.y.z}`、`completed` 的 Document ID 与 URL），并在 `_sdlc/README.md` 托管模式表中将 `_sdlc/scrum/` 标为 `outline`。

### 3.2 场景 A：全新项目落盘
按用户确认后的真实参数，基于 `resources/` 模板一次性生成极简三域目录树：
```text
_sdlc/
├── README.md                          # 唯一事实源总指引（填入已确认的项目名、短码、子项目矩阵、环境表、托管模式）
├── manifest.json                      # 极简机器配置（currentVersion/activeSubprojects/protectedFullPaths/frozenPaths/git）
├── scrum/                             # [本地模式] README.md + backlog.md + sprint{x.y.z}.md + completed/
│                                      # [Outline 模式] 仅放唯一一个 _ref.md 指向 Outline 迭代管理文档树
├── design/
│   └── <ui-subproject>/               # 仅为 has_ui=true 的活跃子项目创建
└── deploy/
    ├── db/<db_id>/                    # 无数据库项目（none）不创建此目录
    │   ├── full/                      # 首次初始化仅写 -- 头注释占位（Hook 自动免弹窗放行）
    │   └── delta/{x.y.z}/             # 仅建版本空目录，严禁生成空 .sql 文件
    └── infra/
        ├── dockerfiles/
        └── <env>/                     # 按确认的环境列表创建（如 local/）
```

### 3.3 场景 B：已有老项目落地（调用 `gzdc-project-onboarder` 的 `apply` 模式）
将用户确认好的元数据、Scrum 托管方式（`local` 或 `outline`）及各模块存量资产接入模式（`migrate` 或 `external_ref`）直接传给 **`gzdc-project-onboarder`**（`apply` 模式），由其完成物理迁移与全仓路径引用同步，或生成 `_ref.md` 原位指针与 `manifest.json` 保护配置。
