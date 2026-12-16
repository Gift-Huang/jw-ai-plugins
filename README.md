# jw-ai-plugins — `GZDC SDLC`

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)

一套同时适配 **Google Antigravity**、**Claude Code** 与 **OpenAI Codex** 的极简研发全生命周期治理（SDLC）AI 插件。

---

## 一、这个插件主要做什么？

在 AI 辅助编程中，需求散落在聊天记录里、UI 没确认就盲写前端代码、数据库与生产部署脚本缺少增量基线，是最容易导致返工与线上事故的三大痛点。

**`GZDC SDLC` 为你的 AI 编程工具统一了「产品原型、迭代管理、部署管理」三大核心交付标准**，同时砍掉一切冗余的形式主义文档（不强制写架构图、部署说明或审查报告）：

1. **统一迭代管理标准（Task-First 敏捷闭环）**：
   - 规定改代码前必须先在当前迭代（`sprint{x.y.z}`）落盘任务并锁死无歧义的「实施详情」（支持本地 Markdown 或团队 [Outline](https://github.com/outline/outline) 云端知识库双后端）；方案一旦确认，AI 可按依赖顺序一气呵成完成整 Sprint 连续开发，写码途中零打断。
2. **统一产品原型标准（纯 HTML 离线直开先行）**：
   - 涉及界面或复杂业务流变更时，AI 先产出 100% 兼容浏览器 `file://` 本地双击直开的单文件交互原型（`index.html`）与双向跳转流程图（`flow-*.html`），经你预览拍板后再动业务代码。
3. **统一部署管理标准（DB 与分环境 Infra 双轨基线）**：
   - 将数据库脚本（`01_DDL` / `02_Seed` / `03_Data`）与容器/K8s 基础设施按环境规范归口为 `full/`（已上线生产基线）与 `delta/{x.y.z}/`（当前迭代增量）双轨演进，上线后一键合流归档。
4. **内置硬门禁与非启用项目零打扰**：
   - **普通项目零干扰**：全局安装后，在没有 `_sdlc/` 目录的项目中自动静默待命，绝不影响日常随意提问与写码。
   - **底层安全拦截**：自动保护 `inactive` 冻结子项目（禁止偷读与修改）、禁止研发期误改 `full/` 生产基线、防止 `_ref.md` 外部引用目录双写，并自动拦截 `rm -rf`、`DROP`、`TRUNCATE`、`kubectl delete`、`git push --force` 等高危命令。

---

## 二、具体会在项目中发生什么？（`_sdlc/` 目录结构）

当你对某个新项目或存量老项目启用本插件后，AI 会在先向你询问确认基础信息的前提下，在项目根目录建立并持续维护如下极简 **`_sdlc/`** 目录（老项目也支持不搬动原文件、仅通过 `_ref.md` 原位引用接入）：

```text
<你的项目根目录>/
└── _sdlc/
    ├── README.md                            # 【唯一事实源】项目画像、子项目矩阵(active/inactive)、环境清单、托管模式
    ├── manifest.json                        # 【机器门禁配置】仅 4 个字段（基准版本 / 活跃端 / full 保护路径 / 冻结路径）
    │
    ├── scrum/                               # 1. 迭代管理（本地模式结构如下；若选 Outline 云端模式则仅放一个 _ref.md）
    │   ├── README.md                        #    迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       #    未排期需求池 ({短码}-BL-0001)
    │   ├── sprint0.1.0.md                   #    当前活跃迭代（纯数字 {x.y.z}，固定 7 列，任务 ID 终身锁定）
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

## 三、具体怎样用？（全流程常用命令与指令）

安装插件后，在任意新项目或已有老项目中打开你的 AI 工具，按研发阶段直接发送自然语言指令或斜杠命令即可驱动完整闭环：

| 研发阶段 | 直接对 AI 发送的指令 / 命令 | AI 会自动执行什么？ |
| :--- | :--- | :--- |
| **1. 项目初始化 / 老项目接入** | `按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录` | 先只读盘点代码库，向你集中确认项目短码、子项目、环境、Scrum 选本地还是 Outline、老资产选物理迁移还是 `_ref.md` 原位引用，确认后一键建好 `_sdlc/`。 |
| **2. 录入需求与单任务开发** | `帮我添加并实现一个支持按手机号导出订单的功能` | 自动先在活跃 `sprint{x.y.z}` 登记任务、向你问清不确定细节锁死「实施详情」；若涉 UI 先生成 `file://` HTML 原型请你双击预览，确认后完成代码与增量 SQL。 |
| **3. 整 Sprint 连续自治开发** | `开始开发当前 sprint 的所有待办任务` | 先全量预检本迭代所有待办任务的「实施详情」与 UI 原型，一次性向你补齐未决项；全部敲定后按依赖顺序连续写完整个 Sprint 代码并实时更新任务状态，途中零追问。 |
| **4. 本地 Scrum 迁移至 Outline** | - Antigravity: `/gzdc-sdlc-migrate-outline`<br/>- Claude Code: `/gzdc-sdlc-claude:gzdc-sdlc-migrate-outline`<br/>- Codex: `$gzdc-sdlc-migrate-outline` | 自动配置本地 git-ignored MCP 凭证，将本地 `_sdlc/scrum/` 所有页面与历史归档无损迁入 Outline 知识库，核验一致后切换为 `_sdlc/scrum/_ref.md` 云端模式。 |
| **5. 提交前交付物合规自检** | `请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物是否已落实` | 唤起只读审计 Subagent，逐项核查双源版本一致性、冻结端零触碰、Sprint 任务同步、HTML 原型离线可用性以及 `full/` 基线未遭篡改与无明文密钥泄露。 |
| **6. 发版把关与上线三步收口** | - 发版前：`请调用 gzdc-release-gatekeeper 做发版前把关`<br/>- 上线后：`当前版本已正式上线，请执行发版收口并由 gzdc-release-gatekeeper 核验` | 发版前输出 `GO / NO-GO` 清单；确认上线后自动完成：① `delta/` 合流进 `full/` 基线 → ② 迁出延期任务并归档当前 Sprint → ③ 按十进制自动开启下一版本 `sprint{next}` 并复核通过。 |

> 想深入了解内部 7 条核心铁律、7 个 Skills、3 个专职 Subagents 与 4 个 Hook 脚本的设计细节，可查阅各平台目录下的全景文档：
> [Antigravity 全景文档](./gzdc-sdlc-antigravity/_doc/README.md) · [Claude Code 全景文档](./gzdc-sdlc-claude/_doc/README.md) · [OpenAI Codex 全景文档](./gzdc-sdlc-codex/_doc/README.md)

---

## 四、怎样安装？（支持 GitHub 与 Gitee 双源）

> **前置环境**：本机已安装 **Python 3.9+**（安全门禁脚本仅使用 Python 标准库，零第三方依赖）。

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

## 开源协议与维护指引

- 本项目基于 [MIT License](./LICENSE) 开源。
- 参与插件开发、构建三端产物或运行单元测试，请查阅 [CONTRIBUTING.md](./CONTRIBUTING.md)。
