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
| **`@Tech-Lead`**<br/>`TechLead` 插件 | 项目统筹 (PM) + 系统架构师 (Architect) | `agy` *(推荐长上下文理解与方案规划)* | **5 Skills + 3 Subagents**<br/>`init` · `migrate-outline` · `design` · `scrum` · `archive` | **禁止修改业务源码与单元测试**（仅允许写 `_sdlc/` 治理契约、HTML 原型与初始化配置，强制通过任务单派单给 `@Developer`） |
| **`@Developer`**<br/>`Developer` 插件 | 全栈程序员 + 单元测试编写者 | `agy` / `codex` / `claude` / `qwen` | **3 Skills + 1 Subagent**<br/>`scrum` · `db` · `infra` + `deliverable-auditor` | **禁止篡改 `_sdlc/design/` 原型、`manifest.json`、`_sdlc/README.md`、`full/` 基线及执行 `prd` 部署**；严禁越权将任务自评为 `✅ 已完成` |
| **`@QA-Ops`**<br/>`QaOps` 插件 | Code Reviewer + 测试工程师 + 测试服部署员 | `codex` *(建议与开发异构，交叉挑刺找 Bug)* | **1 Skill + 2 Subagents**<br/>`qa` + `deliverable-auditor` · `release-gatekeeper` | **业务源码、单测、`design/`、`deploy/`（含 Shell 重定向/`sed -i`）全局强制只读**（仅允许更新 `sprint*.md` 验收状态，彻底杜绝裁判下场改 Bug）；禁止触碰 `prd` 生产部署 |

### 12 个团队角色插件目录索引

| 角色系列 | Antigravity (`agy`) | Claude Code (`claude`) | OpenAI Codex (`codex`) | Qwen Code (`qwen`) |
| :--- | :--- | :--- | :--- | :--- |
| **`@Tech-Lead`** | [`gzdc-sdlc-TechLead-antigravity`](./gzdc-sdlc-TechLead-antigravity/README.md) | [`gzdc-sdlc-TechLead-claude`](./gzdc-sdlc-TechLead-claude/README.md) | [`gzdc-sdlc-TechLead-codex`](./gzdc-sdlc-TechLead-codex/README.md) | [`gzdc-sdlc-TechLead-qwen`](./gzdc-sdlc-TechLead-qwen/README.md) |
| **`@Developer`** | [`gzdc-sdlc-Developer-antigravity`](./gzdc-sdlc-Developer-antigravity/README.md) | [`gzdc-sdlc-Developer-claude`](./gzdc-sdlc-Developer-claude/README.md) | [`gzdc-sdlc-Developer-codex`](./gzdc-sdlc-Developer-codex/README.md) | [`gzdc-sdlc-Developer-qwen`](./gzdc-sdlc-Developer-qwen/README.md) |
| **`@QA-Ops`** | [`gzdc-sdlc-QaOps-antigravity`](./gzdc-sdlc-QaOps-antigravity/README.md) | [`gzdc-sdlc-QaOps-claude`](./gzdc-sdlc-QaOps-claude/README.md) | [`gzdc-sdlc-QaOps-codex`](./gzdc-sdlc-QaOps-codex/README.md) | [`gzdc-sdlc-QaOps-qwen`](./gzdc-sdlc-QaOps-qwen/README.md) |

---

## 二、串行 Git 接力与六态流转工作流（零覆盖冲突）

3 个角色共享同一个项目 `_sdlc/` 三域目录（详见[主页目录结构说明](./README.md#三具体会在项目中发生什么_sdlc-目录结构)），严格遵循 **`git pull` → 执行本角色职责 → `git commit & git push` → 通知下一角色** 的串行接力规范：

```mermaid
sequenceDiagram
    autonumber
    actor PO as 人类 PO
    participant TL as @Tech-Lead (总控与架构)
    participant DEV as @Developer (实现与自测)
    participant QA as @QA-Ops (独立审查与实测)

    PO->>TL: 提出业务需求 / 迭代目标
    TL->>TL: git pull -> 产出 _sdlc/design/ HTML 原型 + 在 sprint{x.y.z} 拆单并锁死「实施详情」(⚪ 待开始)
    TL-->>PO: 请 PO 预览确认 HTML 原型与技术方案
    PO-->>TL: 拍板确认
    TL->>DEV: git commit & git push 契约 -> 群内派单 @Developer

    DEV->>DEV: git pull -> 置为 🟡 进行中 -> 编写业务代码 + 单测 + deploy/**/delta/ 脚本
    DEV->>DEV: 本地编译/Lint/单测全绿 + @gzdc-deliverable-auditor 自检 PASS -> 置为 🔵 待验收
    DEV->>QA: git commit & git push 提测 -> 群内通知 @QA-Ops

    QA->>QA: git pull -> 独立挑刺审查 git diff + 部署 dev/local 测试服真实接口/功能/回归验证
    alt 发现缺陷或合规阻断 (REJECTED)
        QA->>DEV: 状态退回 🟡 进行中 -> git push -> 输出二合一验收报告打回 @Developer 修复
    else 审查与实测全部通过 (PASS)
        QA->>PO: 状态改为 ✅ 已完成 -> git push -> 输出二合一验收报告提请 PO 终验上线
    end

    PO->>TL: 确认已合并主干并正式上线，批准收口
    TL->>TL: git pull -> 执行 /gzdc-sdlc-archive (delta 合流 full + 归档 sprint + 建下个迭代) -> git push
```

### 各角色日常调用速查

| 当前角色 | 核心阶段 | 显式命令示例 | 自然语言派单 Prompt 示例 |
| :--- | :--- | :--- | :--- |
| **`@Tech-Lead`** | 初始化 / 原型设计 / 拆单锁契约 | `/gzdc-sdlc-init`<br/>`/gzdc-sdlc-design`<br/>`/gzdc-sdlc-scrum` | `先 git pull，为退款需求生成离线 HTML 原型，确认后在当前 sprint 拆单锁死实施详情并 git push 派单` |
| **`@Developer`** | 按锁定契约编码、自测与提测 | `/gzdc-sdlc-scrum`<br/>`/gzdc-sdlc-db`<br/>`/gzdc-sdlc-infra` | `先 git pull，按当前 sprint 已锁定的实施详情完成业务代码、增量 SQL 与单测，自测全绿后置为 🔵 待验收并 git push` |
| **`@QA-Ops`** | 独立审查、测试服实测与二合一报告 | `/gzdc-sdlc-qa` | `先 git pull，对当前 sprint 中 🔵 待验收 的任务执行独立 git diff 审查与测试服部署实测，更新状态 git push 后出具二合一验收报告` |
| **`@Tech-Lead`** | 正式上线后三步收口归档 | `/gzdc-sdlc-archive` | `人类 PO 已确认当前版本正式上线，请先 git pull，执行发版收口归档并 git push` |

*(注：命令前缀在 Antigravity 与 Qwen Code 中为 `/`，在 Codex 中为 `$`，在 Claude Code 中为 `/<插件清单名>:`。)*

---

## 三、怎样安装团队角色插件？（支持 GitHub 与 Gitee 双源）

> **前置环境**：本机已安装 **Python 3.9+**（安全门禁脚本仅使用 Python 标准库，零第三方依赖）。
>
> **互斥启用提醒**：**每个机器人的 CLI 实例内仅安装启用它所属的那一个角色插件**（例如 `@Tech-Lead` 实例只装 `TechLead` 包，`@QA-Ops` 实例只装 `QaOps` 包，切勿在同一个 CLI 实例内同时启用多个角色包或与单人 `Solo` 包混装，避免多套 Hook 门禁叠加）。

---

### 1. Google Antigravity（`agy`）

| 角色 | 仓库目录名 (`<DIR>`) | 安装后清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-antigravity` | `gzdc-sdlc-techlead-antigravity` |
| **`@Developer`** | `gzdc-sdlc-Developer-antigravity` | `gzdc-sdlc-developer-antigravity` |
| **`@QA-Ops`** | `gzdc-sdlc-QaOps-antigravity` | `gzdc-sdlc-qaops-antigravity` |

- **从 GitHub 安装**（按机器人所属角色三选一）：
  ```bash
  # [@Tech-Lead]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-TechLead-antigravity

  # [@Developer]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-Developer-antigravity

  # [@QA-Ops]
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-QaOps-antigravity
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
  claude plugin install gzdc-sdlc-qaops-claude@jw-ai-plugins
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
  codex plugin add gzdc-sdlc-qaops-codex@jw-ai-plugins
  ```
- **日常管理**：`codex plugin list` · `codex plugin marketplace upgrade` · `codex plugin remove <插件名>@jw-ai-plugins`

---

### 4. Qwen Code（`qwen`）

| 角色 | 仓库目录名 (`<DIR>`) | 安装后清单名 (`<NAME>`) |
| :--- | :--- | :--- |
| **`@Tech-Lead`** | `gzdc-sdlc-TechLead-qwen` | `gzdc-sdlc-techlead-qwen` |
| **`@Developer`** | `gzdc-sdlc-Developer-qwen` | `gzdc-sdlc-developer-qwen` |
| **`@QA-Ops`** | `gzdc-sdlc-QaOps-qwen` | `gzdc-sdlc-qaops-qwen` |

- **从 GitHub 安装**（按机器人所属角色三选一）：
  ```bash
  # [@Tech-Lead]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-TechLead-qwen && rm -rf /tmp/jw-ai-plugins

  # [@Developer]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-Developer-qwen && rm -rf /tmp/jw-ai-plugins

  # [@QA-Ops]
  git clone --depth 1 https://github.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/gzdc-sdlc-QaOps-qwen && rm -rf /tmp/jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装** *(将 `<DIR>` 替换为上表对应目录名)*：
  ```bash
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && qwen extensions install /tmp/jw-ai-plugins/<DIR> && rm -rf /tmp/jw-ai-plugins
  ```
- **日常管理**：交互界面内 `/extensions`（或 `/extensions list`） · `qwen extensions disable/enable <NAME>` · `qwen extensions uninstall <NAME>`
