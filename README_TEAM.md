# 多 AI 角色组团协同开发指南（`1 Human PO + 3 Agents`）

[← 返回个人开发版主页（`README.md`）](./README.md)

本文档专门面向**「多 AI 机器人组团协同开发」**情景（例如在飞书群 / 企微群 / Slack 或多终端中，由 **1 名人类产品负责人 + 3 个专职 AI 角色** 协同完成软件研发全生命周期）。

> 如果你只是**一个人使用单个 AI 工具**开发项目，无需安装本页的角色拆分插件，直接返回 **[主页安装单人全栈版](./README.md)** 即可。

---

## 一、为什么多 AI 组团需要专门的角色插件？

遵循**「共享上下文且无利益冲突的岗位合并，存在运动员/裁判员冲突或生产高危权限的岗位隔离」**原则，我们将传统软件研发的 5 个技术岗位（项目经理、系统架构师、开发工程师、代码审查员、测试与测试服部署工程师）收敛为 **3 个独立 AI 角色**。

如果给 3 个 AI 角色装同一套无权限区分的插件，很容易出现“架构师聊完顺手把代码写了”或“测试员测出 Bug 自己下场替开发改代码（裁判下场踢球）”。因此本仓库专门从同一套 `_sdlc/` 核心协议编译出 **3 套物理隔离的角色插件 × 4 大平台 = 12 个团队专用插件包**：

| 群内角色 | 合并承担的岗位 | 推荐 CLI 选型 | 内置组件（最小权限裁剪） | Python Hook 物理硬门禁（代码级防越权） |
| :--- | :--- | :--- | :--- | :--- |
| **人类 (你)**<br/>`Product Owner` | 产品负责人 / 业务决策人 | 人类群主 | — | **掌舵与拍板**：决定做什么、拍板原型与技术方案取舍、终验测试环境效果、批准合并主干与正式上线 |
| **`@Tech-Lead`**<br/>`TechLead` 插件 | 项目统筹 (PM) + 系统架构师 (Architect) | `agy` *(推荐长上下文理解与方案规划)* | **5 Skills + 3 Subagents**<br/>`init` · `migrate-outline` · `design` · `scrum` · `archive` | **禁止修改业务源码与单元测试**（允许写 `_sdlc/` 治理契约与 HTML 原型、`doc/` 架构文档、`README*.md`；负责向 PO 推荐确认 `devBranch`、技术/实施方案与新页面原型后派单） |
| **`@Developer`**<br/>`Developer` 插件 | 全栈程序员 + 单元测试与部署脚本开发者 | `agy` / `codex` / `claude` / `qwen` | **3 Skills + 1 Subagent**<br/>`scrum` · `db` · `infra` + `deliverable-auditor` | **禁止篡改 `_sdlc/design/` 原型、`manifest.json`、`_sdlc/README.md`、`full/` 基线、强推共享分支及执行 `prd` 部署**；严禁越权将任务自评为 `✅ 已完成` |
| **`@QA-Ops`**<br/>`QA-Ops` 插件 | Code Reviewer + 测试工程师 + 测试服部署执行员 | `codex` *(建议与开发异构，交叉挑刺找 Bug)* | **1 Skill + 2 Subagents**<br/>`qa` + `deliverable-auditor` · `release-gatekeeper` | **业务源码、开发单测、`design/`、`deploy/` 部署脚本（含 Shell 重定向/`sed -i`）全局强制只读**（部署脚本由 `@Developer` 开发，Ops 仅执行并在有问题时打回；仅允许更新 `sprint*.md` 状态、在 `e2e/`/`qa/`/`test-results/` 写独立验收测试与报告及在项目级 CLI 配置目录装配所需 MCP/Skill/Rule；全角色硬拦截篡改 `.role.*.md` 与 `hooks.json`/`gzdc-sdlc*` 门禁脚本）；禁止触碰 `prd` 生产部署 |

### 12 个团队角色插件目录索引

| 角色系列 | Antigravity (`agy`) | Claude Code (`claude`) | OpenAI Codex (`codex`) | Qwen Code (`qwen`) |
| :--- | :--- | :--- | :--- | :--- |
| **`@Tech-Lead`** | [`gzdc-sdlc-TechLead-antigravity`](./gzdc-sdlc-TechLead-antigravity/README.md) | [`gzdc-sdlc-TechLead-claude`](./gzdc-sdlc-TechLead-claude/README.md) | [`gzdc-sdlc-TechLead-codex`](./gzdc-sdlc-TechLead-codex/README.md) | [`gzdc-sdlc-TechLead-qwen`](./gzdc-sdlc-TechLead-qwen/README.md) |
| **`@Developer`** | [`gzdc-sdlc-Developer-antigravity`](./gzdc-sdlc-Developer-antigravity/README.md) | [`gzdc-sdlc-Developer-claude`](./gzdc-sdlc-Developer-claude/README.md) | [`gzdc-sdlc-Developer-codex`](./gzdc-sdlc-Developer-codex/README.md) | [`gzdc-sdlc-Developer-qwen`](./gzdc-sdlc-Developer-qwen/README.md) |
| **`@QA-Ops`** | [`gzdc-sdlc-QA-Ops-antigravity`](./gzdc-sdlc-QA-Ops-antigravity/README.md) | [`gzdc-sdlc-QA-Ops-claude`](./gzdc-sdlc-QA-Ops-claude/README.md) | [`gzdc-sdlc-QA-Ops-codex`](./gzdc-sdlc-QA-Ops-codex/README.md) | [`gzdc-sdlc-QA-Ops-qwen`](./gzdc-sdlc-QA-Ops-qwen/README.md) |

---

## 二、跨服务器（多机器）版本分支 `{x.y.z}`、本机 `.WorkTree` 隔离与串行 Git 接力工作流

3 个角色通常部署在**不同的电脑或独立服务器**上，仅通过**远端 Git 仓库（`origin`）**（及可选的 Outline MCP）共享同一个项目 `_sdlc/` 三域目录（详见[主页目录结构说明](./README.md#三具体会在项目中发生什么_sdlc-目录结构)）：
- **`.WorkTree` 仅在 `@Developer` 所在服务器本机存在**：`@Developer` 在本机 `../.WorkTree/<repo>/<TaskID>` 完成 Task 开发后，合并回本机 `{x.y.z}` 分支、立即删除本机 worktree，并通过 `git push origin {x.y.z}` 推送远端；`@Tech-Lead` 与 `@QA-Ops` 在各自服务器上无需看到 `@Developer` 的 worktree。
- **防卡旧版本分支三步同步**：`@Developer` 与 `@QA-Ops` 每次开工前必先 `git fetch origin --prune --tags` 并拉取 `<devBranch>` 读取最新真实 `currentVersion`（顺手 `git branch -d` 清理本机已归档旧分支），再检出 `origin/{x.y.z}`，避免跨迭代时停留在上一版旧分支。
- **弹性链式接力与角色别名解耦**：默认采用最省跳数的链式流转（`PO ↔ Tech-Lead → Developer → QA-Ops`，`REJECTED` 默认直连打回开发修复；连续 ≥ 2 轮未收敛或契约冲突时弹性升级 `Tech-Lead` / PO 裁决）；在多机器人群聊网关（如 `agent-hub`）中，各角色自动识别群上下文声明的角色机器人真实 `@名称` 或遵从用户当轮显式指定的交接对象，无需将机器人名称硬编码写死。
- **原型 Web Server 自动覆盖预览（不改 Git 行为）**：`@Tech-Lead` 产出或更新 `_sdlc/design/<subproject>/` HTML 原型时，若尚未记录 Web Server 配置会先询问用户（本地文件夹或远程 IP + 文件夹），完成后自动将原型拷贝至 `<WebServer文件夹>/<subproject>/` 并覆盖已有文件，方便人类 PO 在线直开预览。
- **Outline 模式跨机凭证说明**：若 Scrum 采用 Outline 云端模式，因 MCP Token 文件被 `.gitignore` 保护不入 Git，3 台服务器各自首次接入时均须在本机配好 `outline` MCP。

```mermaid
sequenceDiagram
    autonumber
    actor PO as 人类 PO
    participant TL as @Tech-Lead (服务器 A · 总控与架构)
    participant DEV as @Developer (服务器 B · 实现与自测)
    participant QA as @QA-Ops (服务器 C · 独立审查与实测)

    PO->>TL: 初始化确认开发分支 devBranch 与远端 origin / 提出本 Sprint 目标
    TL->>TL: git pull origin devBranch -> 切出/同步 {x.y.z} 分支 -> 同步 HTML 原型 + 在 sprint{x.y.z} 锁死第 8 列「实施详情」(⚪ 待开始)
    TL-->>PO: 若属新功能/新页面/大幅改版/复杂流程图或方案留白，请 PO 预览拍板（既有页明确局部小改直接同步直通）
    PO-->>TL: 拍板确认 (如命中前置确认门槛)
    TL->>DEV: git commit & git push -u origin {x.y.z} -> 群内派单 @Developer

    DEV->>DEV: git fetch -> 同步 devBranch 确认最新 {x.y.z} (清理本机已归档旧分支) -> 检出 origin/{x.y.z}
    DEV->>DEV: 在服务器 B 本机 ../.WorkTree/<repo>/<TaskID> 建 worktree 开发代码+单测+delta/ -> pull 最新 {x.y.z} 后 merge 并删除本机 worktree
    DEV->>QA: 自测全绿 + @gzdc-deliverable-auditor 确认本机无漏合 worktree -> 置为 🔵 待验收 -> git push origin {x.y.z} 通知 @QA-Ops

    QA->>QA: git fetch -> 同步 devBranch 确认最新 {x.y.z} -> 检出 origin/{x.y.z} 审查 git diff (devBranch...{x.y.z}) + 部署 dev/local 实测
    alt 发现缺陷或合规阻断 (REJECTED)
        QA->>DEV: 状态退回 🟡 进行中 -> git push origin {x.y.z} -> 输出二合一验收报告打回 @Developer 在服务器 B .WorkTree 修复
    else 审查与实测全部通过 (PASS)
        QA->>PO: 状态改为 ✅ 已完成 -> git push origin {x.y.z} -> 输出二合一验收报告提请 PO 终验上线
    end

    PO->>TL: 确认已正式上线，批准归档收口
    TL->>TL: git fetch & pull origin/{x.y.z} -> /gzdc-sdlc-archive (delta 合流 full + 归档 sprint + 建下个迭代) -> merge 回 devBranch + 打 {x.y.z} Tag + push 远端 devBranch + 删服务器 A 本地 {x.y.z} 分支
```

### 各角色日常调用速查

| 当前角色 | 核心阶段 | 显式命令示例 | 自然语言派单 Prompt 示例 |
| :--- | :--- | :--- | :--- |
| **`@Tech-Lead`** | 初始化定 `devBranch` / 切 `{x.y.z}` 分支锁契约 | `/gzdc-sdlc-init`<br/>`/gzdc-sdlc-design`<br/>`/gzdc-sdlc-scrum` | `从开发分支切出当前版本分支，为退款需求生成离线 HTML 原型，确认后在当前 sprint 锁死实施详情并推送版本分支派单` |
| **`@Developer`** | `../.WorkTree` 按 Task 隔离编码、合并清理与提测 | `/gzdc-sdlc-scrum`<br/>`/gzdc-sdlc-db`<br/>`/gzdc-sdlc-infra` | `切到当前版本分支 git pull，在项目同级 ../.WorkTree 按 Task 完成代码、增量 SQL 与单测，合并回版本分支并删除 worktree，置为 🔵 待验收后 git push` |
| **`@QA-Ops`** | `{x.y.z}` 分支独立审查、测试服实测与二合一报告 | `/gzdc-sdlc-qa` | `切到当前版本分支 git pull，对 🔵 待验收 任务做独立 git diff 审查与测试服部署实测，更新状态推送版本分支后出具二合一验收报告` |
| **`@Tech-Lead`** | 正式上线后归档、合入 `devBranch`、打 Tag 与删版本分支 | `/gzdc-sdlc-archive` | `人类 PO 已确认当前版本正式上线，请拉取最新版本分支，执行发版收口归档（合并回 devBranch、打 Tag、推送远端并删除本地版本分支）` |

*(注：命令前缀在 Antigravity 与 Qwen Code 中为 `/`，在 Codex 中为 `$`，在 Claude Code 中为 `/<插件清单名>:`。)*

---

## 三、怎样安装团队角色插件？（支持 GitHub 与 Gitee 双源）

> **前置环境**：本机已安装 **Python 3.9+**（安全门禁脚本仅使用 Python 标准库，零第三方依赖）。
>
> **互斥启用提醒**：**每个机器人的 CLI 实例内仅安装启用它所属的那一个角色插件**（例如 `@Tech-Lead` 实例只装 `TechLead` 包，`@QA-Ops` 实例只装 `QA-Ops` 包，切勿在同一个 CLI 实例内同时启用多个角色包或与单人 `Solo` 包混装，避免多套 Hook 门禁叠加）。

---

### 1. Google Antigravity（`agy`）

| 角色 | 仓库目录名 (`<DIR>`) | 安装后清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-antigravity` | `gzdc-sdlc-techlead-antigravity` |
| **`@Developer`** | `gzdc-sdlc-Developer-antigravity` | `gzdc-sdlc-developer-antigravity` |
| **`@QA-Ops`** | `gzdc-sdlc-QA-Ops-antigravity` | `gzdc-sdlc-qa-ops-antigravity` |

- **从 GitHub 安装**（按机器人所属角色三选一）：
  ```bash
  # [@Tech-Lead]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-TechLead-antigravity

  # [@Developer]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-Developer-antigravity

  # [@QA-Ops]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-QA-Ops-antigravity
  ```
- **从 Gitee（国内镜像）安装** *(将 `<DIR>` 替换为上表对应目录名)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/<DIR> && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：`agy plugin list` · `agy plugin disable/enable <NAME>` · `agy plugin uninstall <NAME>`

---

### 2. Claude Code（`claude`）

- **第 1 步：添加插件源（GitHub 或 Gitee 二选一）**：
  ```bash
  # GitHub 源
  claude plugin marketplace add jackyaiwu/jw-ai-plugins

  # 或 Gitee 国内镜像源
  claude plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git
  ```
- **第 2 步：按机器人所属角色安装（三选一）**：
  ```bash
  # [@Tech-Lead]
  claude plugin install gzdc-sdlc-techlead-claude@jw-ai-plugins

  # [@Developer]
  claude plugin install gzdc-sdlc-developer-claude@jw-ai-plugins

  # [@QA-Ops]
  claude plugin install gzdc-sdlc-qa-ops-claude@jw-ai-plugins
  ```
- **日常管理**：`claude plugin list` · `claude plugin uninstall <插件名>`

---

### 3. OpenAI Codex（`codex`）

- **第 1 步：添加插件源（GitHub 或 Gitee 二选一）**：
  ```bash
  # GitHub 源
  codex plugin marketplace add jackyaiwu/jw-ai-plugins

  # 或 Gitee 国内镜像源
  codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git
  ```
- **第 2 步：按机器人所属角色安装（三选一）**：
  ```bash
  # [@Tech-Lead]
  codex plugin add gzdc-sdlc-techlead-codex@jw-ai-plugins

  # [@Developer]
  codex plugin add gzdc-sdlc-developer-codex@jw-ai-plugins

  # [@QA-Ops]
  codex plugin add gzdc-sdlc-qa-ops-codex@jw-ai-plugins
  ```
- **日常管理**：`codex plugin list` · `codex plugin marketplace upgrade` · `codex plugin remove <插件名>@jw-ai-plugins`

---

### 4. Qwen Code（`qwen`）

| 角色 | 仓库目录名 (`<DIR>`) | 安装后清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-qwen` | `gzdc-sdlc-techlead-qwen` |
| **`@Developer`** | `gzdc-sdlc-Developer-qwen` | `gzdc-sdlc-developer-qwen` |
| **`@QA-Ops`** | `gzdc-sdlc-QA-Ops-qwen` | `gzdc-sdlc-qa-ops-qwen` |

- **从 GitHub 安装**（按机器人所属角色三选一）：
  ```bash
  # [@Tech-Lead]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-TechLead-qwen && rm -rf /tmp/jw-ai-plugins

  # [@Developer]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-Developer-qwen && rm -rf /tmp/jw-ai-plugins

  # [@QA-Ops]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-QA-Ops-qwen && rm -rf /tmp/jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装** *(将 `<DIR>` 替换为上表对应目录名)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/<DIR> && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：交互界面内 `/extensions`（或 `/extensions list`） · `qwen extensions disable/enable <NAME>` · `qwen extensions uninstall <NAME>`
