---
name: gzdc-sdlc-ops
description: >-
  Multi-environment (actual project subset among local, dev, test, uat, prd) read-only deployment execution and live database
  data-impact / 03_Data migration verification workflow. Before deploying, checks delta/{x.y.z}/ DB
  changes against target environment live data: auto-deploys local, dev, test, and uat without confirmation
  (bouncing back to @Developer without creating Sprint tasks if 03_Data migration/patch is needed or
  deployment fails, aborting and notifying PO after 2 failed fix attempts); requires explicit PO
  confirmation before prd deployment (immediately aborting and alerting PO if prd live data requires
  03_Data migration or prd deployment fails); hands off to @QA for full verification (dev) or Smoke Test (uat/prd).
---

# 多环境部署执行与存量数据影响核查 (`gzdc-sdlc-ops`)

本技能用于按照 `_sdlc/deploy/`（DB 增量脚本 + Infra 环境编排）与 `_sdlc/README.md` / `manifest.json` 登记的实际环境与服务器 IP 地址，将待发布版本 `{x.y.z}` 部署至目标环境（按项目实际拥有的环境执行，如 **`local` / `dev` / `test` / `uat` / `prd`** 中的实际组合，不一定有全套环境），并在执行前核查数据库改动对目标环境现有存量数据的影响。

> **运维角色（`@Ops`）隔离与安全红线**：
> 1. **仓库文件 100% 只读**：多角色模式下，`@Ops` 对所有业务源码、开发单测、`_sdlc/scrum/` 任务表、`_sdlc/design/` 原型及 `_sdlc/deploy/`（DB SQL 与 Infra 部署脚本）**全局强制只读**（不在 Sprint 新建任何任务，也不直接动手改 SQL 或部署脚本；仅允许在本机 Workspace CLI 隐藏目录 `.agents/`、`.codex/`、`.qwen/`、`.claude/`、`.mcp.json` 自助配置连接目标环境的 SSH/DB/K8s MCP、Skill 与本地 Rule，以及写入系统 `/tmp/` 临时目录，严禁篡改 `.role.*.md` 与门禁脚本自身）。*（注：在单兵 `solo` 模式下，发现 `local/dev/uat` 需补 `03_Data` 或修部署脚本时，由单兵 Agent 自行切回开发态在 `../.WorkTree` 修复合并后再继续部署。）*
> 2. **环境审批分级**：**`local`、`dev`、`test`、`uat` 免确认自动执行部署**；**`prd` 生产环境部署必须先向人类 PO 汇报变更范围并获得显式确认批准**。
> 3. **异常分流与 2 次修改熔断**：
>    - **`local` / `dev` / `test` / `uat`**：无论是存量数据需要补充/修补 `03_Data` 脚本，还是部署脚本 / `01_DDL` 执行报错，一律直接通知 `@Developer` 修复后重部署；**若 `@Developer` 连续修改 2 次后仍未通过，立即中断部署并通知人类 PO**；
>    - **`prd`**：无论是在部署前检查发现生产库真实存量数据仍需补 `03_Data` 迁移，还是 `prd` 部署执行报错，**一律立即中断 `prd` 部署并通知人类 PO 决策怎样处理**（严禁绕开 UAT 直接让 `@Developer` 改完直发 `prd`，也严禁擅自改动生产现场）。

---

## 第 1 步：同步待部署版本分支与确认目标环境

1. 读取 `_sdlc/manifest.json` 确认 `git` 配置（`enabled` / `devBranch`）：
   - **当 `git.enabled: true`**：
     - **跨机器防卡旧分支三步同步（`@Ops` 必做）**：若有远端 `origin`，严禁仅按本机残留旧分支盲目 `git pull`！必须依次执行：
       1. `git fetch origin --prune --tags`；
       2. `git checkout <devBranch> && git pull origin <devBranch>`（读取最新 `manifest.json` 的真实活跃版本 `{x.y.z}`，并顺手 `git branch -d` 清理本机已合入 `<devBranch>` 的历史旧版本分支）；
       3. `git checkout "{x.y.z}" && git pull origin "{x.y.z}"`（首次检出用 `git checkout -b "{x.y.z}" --track "origin/{x.y.z}"`），确保本机处于最新待部署提交（严禁建 `.WorkTree` 或执行归档合并）。
     - 若 `manifest.json` 尚未配置 `git` 字段，暂停并提醒 `@Tech-Lead` 先完成 Git 基准分支初始化。
   - **当 `git.enabled: false`**（仅单机 `solo` 模式）：跳过 Git 同步，直接使用本地文件。
2. 读取 `_sdlc/README.md`（及 `manifest.json` 的 `environments`），确认项目实际登记的目标环境与对应服务器 IP 地址（如仅有 `dev + prd` 或 `uat + prd` 时按实际环境流转）、对应编排入口 `_sdlc/deploy/infra/<env>/`（或 `_ref.md` 指向路径）及数据库实例。
   - *(发版前校验：若目标环境为 `uat` 或 `prd`，先调用只读子智能体 **`gzdc-release-gatekeeper`** 的 `pre-release` 模式核验当前迭代任务与增量脚本就绪状态。)*

---

## 第 2 步：核查数据库改动与目标环境存量数据迁移需求

当项目的数据库实例不为 `none`，且本迭代 `_sdlc/deploy/db/<db_id>/delta/{x.y.z}/`（或 `_ref.md` 外部路径）存在 SQL 改动（或版本 `git diff` 涉及表结构/数据模型变更）时，**在执行任何写库或容器发布前**先做只读存量数据评估：

1. **对比增量脚本与目标库真实存量数据**：
   - 审阅 `delta/{x.y.z}/` 下的 `{x.y.z}_01_DDL.sql`、`02_Seed[.sql|_{env}.sql]` 与 `{x.y.z}_03_Data[_{env}].sql`；
   - 只读查询目标环境数据库的受影响表结构、行数与数据分布，检查本次 DB 改动是否会触动现有存量数据并需要做 data migration / patch（例如：非空存量表的字段删除/重命名/类型收缩、新增无默认值的 `NOT NULL` 或唯一约束而存量存在空值/重复值、历史枚举/状态码语义变更、表拆分合并），以及现有的 `{x.y.z}_03_Data[_{env}].sql` 是否存在语法/幂等缺陷或漏盖了目标环境新发现的存量数据形态。
2. **判定分流**：
   - **无需额外数据迁移（或现有 `{x.y.z}_03_Data[_{env}].sql` 已安全、幂等地完整覆盖）** → 直接进入第 3 步执行部署。
   - **需要补充 data migration / patch 或现有 `03_Data` 脚本有问题**：
     - **不在 `sprint{x.y.z}` 新建任务**；
     - **若目标环境为 `local` / `dev` / `uat`**：暂停当前部署，向 `@Developer` 明确反馈目标环境发现的存量数据特征与 `03_Data` 更新要求（`solo` 模式自行切回 `../.WorkTree` 更新 `{x.y.z}_03_Data[_{env}].sql` 并合并回 `{x.y.z}`）；待 `@Developer` 更新推送后重新回到第 1 步拉取部署。**若同一问题 `@Developer` 修改 2 次后仍未通过，立即中断部署并通知人类 PO**。
     - **若目标环境为 `prd`**：**立即中断 `prd` 部署并通知人类 PO**，详细说明生产库发现的存量数据差异与风险，由 PO 决策后续处理（不得跳过测试/UAT 直接让开发改完发生产）。

---

## 第 3 步：执行 DB 增量脚本与目标环境部署

1. **检查环境审批门槛**：
   - **`local` / `dev` / `uat`**：免确认自动执行；
   - **`prd`**：必须先向人类 PO 列出待执行的 `{x.y.z}` Commit SHA、DB 增量脚本清单与生产服务影响面，**获得人类 PO 显式确认后**方可执行。
2. **按序执行 DB 增量脚本** *(存在对应非空增量文件时)*：
   - 在目标环境数据库按严格顺序执行：`{x.y.z}_01_DDL.sql` → `{x.y.z}_02_Seed.sql` / `{x.y.z}_02_Seed_{env}.sql` → `{x.y.z}_03_Data.sql` / `{x.y.z}_03_Data_{env}.sql`，校验执行返回码与受影响行数。
3. **只读执行 Infra 部署脚本**：
   - 按 `_sdlc/deploy/infra/<env>/`（及共享 `dockerfiles/`，或 `_ref.md` 原路径）执行镜像构建与容器/K8s 更新，核验进程存活、端口监听与启动日志无异常。
4. **部署执行报错处置**：
   - **`local` / `dev` / `uat` 报错**：严禁自行修改部署脚本或 SQL，附上完整报错定位直接打回 `@Developer` 修复后重部署；**若 `@Developer` 连续修改 2 次后仍未部署通过，立即中断部署并通知人类 PO**；
   - **`prd` 报错**：**立即中断后续动作并通知人类 PO**，附上报错现场与当前库/服务状态，交由 PO 决定回滚或排障方案。

---

## 第 4 步：链式交接 `@QA` 执行实测或 Smoke Test

目标环境部署与健康探针确认就绪后，输出简明部署结果（目标环境、分支与 Commit SHA、已执行的 DB 增量脚本、服务访问入口），并自动链式交接给测试角色（**`@QA`**；群聊网关中优先使用上下文声明的对应角色真实 `@机器人名称`）：
- **`dev`（或 `local`）部署完成** → 通知 **`@QA`** 对 `🔵 待验收` 任务执行独立 `git diff` Code Review 与全量功能/接口/安全实测；
- **`uat` 或 `prd` 部署完成** → 通知 **`@QA`** 在已部署的 `UAT` 或 `Prd` 环境执行 **Smoke Test**。
