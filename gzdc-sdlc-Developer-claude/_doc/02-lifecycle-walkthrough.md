# 02 - 端到端研发全生命周期实战流转指南 (v2.2 · Claude Code · @Developer 实现与自测版 · developer)

本文档按研发时间线，展示 `gzdc-sdlc-Developer-claude` 在极简三域（`scrum` / `design` / `deploy`）下的完整闭环流转。

---

## 全流程闭环时序图

```mermaid
sequenceDiagram
    autonumber
    actor User as 开发者 / 用户
    participant Hook as Python Hooks (门禁与注入)
    participant Main as 主 Agent (7 条铁律 + 7 Skills)
    participant Sub as 专职 Subagents (接入 / 审计 / 守门)

    Note over User,Sub: 阶段 1：前置询问确认 + 三域初始化 / 老项目标准迁移或原位接入
    Hook->>Main: SessionStart 多工作区回溯注入版本、冻结路径与活跃 sprint
    User->>Main: "按 gzdc-sdlc 极简规范初始化或接入当前项目"
    alt 全新项目
        Main->>User: 询问确认不确定参数 + Scrum 选 Outline(URL/Token) 还是本地
        User-->>Main: 确认参数与 Scrum 托管方式
        Main->>Main: gzdc-sdlc-init 按确认参数建 _sdlc/ (若选 Outline 则配 .mcp.json + 远端建树 + 留 _ref.md)
    else 已有项目
        Main->>Sub: 调用 gzdc-project-onboarder (discover 只读盘点存量资产与引用脚本，零文件写入)
        Sub-->>Main: 返回推断参数、存量资产与迁移影响面
        Main->>User: 询问确认参数 + Scrum 选 Outline/本地 + 存量资产选「标准迁移 (migrate)」或「原位引用 (_ref.md)」
        User-->>Main: 确认参数与模式
        Main->>Sub: 调用 gzdc-project-onboarder (apply 执行标准迁移或建 _ref.md，Scrum 按选定落地本地或 Outline)
    end

    Note over User,Sub: 阶段 2：前置锁死「实施详情」与 file:// 离线 HTML 原型先行
    User->>Main: 添加 Task / 提出修改 / 或指令"开始做整个 Sprint"
    Main->>Main: gzdc-sdlc-scrum 预检单条或整 Sprint 所有待办 Task 的「实施详情」
    Main->>User: 对缺失具体方案或有疑问的 Task 逐个询问拍板 (+ 请用户双击预览确认 index.html ↔ flow-*.html)
    User-->>Main: 逐项拍板确认
    Main->>Main: 将确定方案与 HTML 路径全部回填锁死至 sprint1.2.3「实施详情」列

    Note over User,Sub: 阶段 3：整 Sprint 连续自治编码与 DB / Infra 演进（写码期零追问）
    Main->>Main: 按依赖顺序一气呵成完成整 Sprint 多端代码 + 增量脚本 + 测试，实时同步各 Task 状态
    Note right of Hook: 偷读/修改冻结端 · 误改内外部 full/ (含 Shell 重定向绕过)<br/>_ref.md 双写 · 免 TABLE TRUNCATE / Git 强推等均强制弹窗拦截

    Note over User,Sub: 阶段 4：提交前只读审计
    Main->>Sub: 调用 gzdc-deliverable-auditor (校验双源一致性 / scrum / HTML / deploy)
    Sub-->>Main: 返回 PASS 或 BLOCKED
    Main->>Main: 修复 Blocker 直至 PASS

    Note over User,Sub: 阶段 5：发版把关与上线三步收口
    Main->>Sub: 调用 gzdc-release-gatekeeper (pre-release) -> 输出 GO
    User->>Main: "当前版本已正式上线，请执行发版收口"
    Main->>Hook: gzdc-sdlc-archive 将 DB (含通用 Seed 多环境同步) 与双轨 Infra 合流写入 full/
    Hook->>User: 弹窗确认允许更新生产全量基线 full/
    User-->>Hook: 批准放行
    Main->>Main: 迁出未上线延期任务 -> sprint1.2.3 归档 completed (本地或 Outline) -> 自动建 sprint1.2.4 并同步 _ref.md/版本号
    Main->>Sub: 调用 gzdc-release-gatekeeper (post-release) -> 输出 ARCHIVE PASS
```

---

## 常用一键对话 Prompt

1. **初始化 / 老项目接入（自动询问参数、是否用 Outline 及是否迁移）**：
   > `按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录`
2. **后期将本地 Scrum 一键迁移至 Outline**：
   > `/gzdc-sdlc-developer-claude:gzdc-sdlc-migrate-outline`（或：`把当前项目的本地 _sdlc/scrum 迁移到 Outline`）
3. **提交代码前交付物合规自检**：
   > `请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物（scrum / design / deploy）是否已落实`
4. **版本正式上线后三步收口归档**：
   > `当前版本已正式上线，请执行发版收口（full 合流、Sprint 归档、创建下个迭代）并由 gzdc-release-gatekeeper 核验`
