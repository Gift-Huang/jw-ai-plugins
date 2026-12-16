---
name: gzdc-sdlc-infra
description: >-
  Manage Dockerfiles, Docker Compose, Kubernetes (K8s) manifests, and environment deployment scripts
  under _sdlc/deploy/infra/ (shared dockerfiles/ plus local/, dev/, prd/ environment folders with
  optional full/ and delta/{x.y.z}/ dual-track baselines, or _ref.md external target paths).
  Use when creating, updating, or reviewing container builds, K8s YAML, or deployment scripts.
---

# 基础设施与分环境部署管理 (`_sdlc/deploy/infra/`)

## 1. 前置检查

操作前先读取 `_sdlc/README.md`：
1. 获取项目的「环境列表」（如 `local`、`dev`、`prd`）与活跃子项目清单；
2. 检查 `_sdlc/deploy/infra/_ref.md`（或某环境下的 `_ref.md`）是否存在：若为 `external_ref` 模式，直接在 `_ref.md` 映射的原物理路径维护，严禁在 `_sdlc/` 内双写。

---

## 2. 极简目录结构（`dockerfiles/` + 各环境目录）

`_sdlc/deploy/infra/` 下统一按 **「共用镜像构建 + 各目标环境」** 直观组织：

```text
_sdlc/deploy/infra/
├── dockerfiles/                           # 跨环境共用的各子项目镜像构建文件
│   ├── server.Dockerfile                  # 例：docker build -f _sdlc/deploy/infra/dockerfiles/server.Dockerfile ./server
│   └── admin.Dockerfile
├── local/                                 # 本地环境编排（如全栈联调 docker-compose.yml / start.sh）
├── dev/                                   # 测试环境部署（如 docker-compose.yml + deploy.sh + .env.example）
└── prd/                                   # 生产环境部署（按项目实际复杂度弹性组织）
    ├── server/                            # （多微服务时按子项目分；单服务可直接在 prd/ 下放配置）
    │   ├── deploy.sh
    │   ├── full/                          # （按需，如 K8s 基线）已上线稳定 YAML 基线，受 Hook 保护
    │   └── delta/{x.y.z}/                 # （按需）本迭代变更的 YAML 配置（上线后合流回 full/）
    └── admin/
        ├── deploy.sh
        ├── full/
        └── delta/{x.y.z}/
```
*(例外边界：微信小程序 `project.config.json`、Expo `app.json` / `eas.json` 等三方 CLI 硬编码要求在源码根目录的文件保留在对应子项目根目录。)*

---

## 3. 核心原则与安全红线

1. **按环境弹性启用 `full/delta`**：
   - `local/`、`dev/` 等轻量环境直接平铺 `docker-compose.yml` 与脚本即可，不强套 `full/delta`；
   - `prd/`（如生产 K8s 清单）若启用了 `full/` + `delta/{x.y.z}/` 双轨，则与数据库纪律一致：**研发期严禁修改 `full/`**，只改 `delta/{x.y.z}/`（无变更不建空 `.yaml`），正式上线后再合流回 `full/`。
2. **环境与机密隔离**：严禁跨环境混写连接串；严禁在纳入 Git 的任何脚本或 YAML 中硬编码明文密码、私钥或 API Key（仅提交 `.env.example` 或云端密钥库键名映射）。
3. **高危动作先审批**：执行 `kubectl delete`、`helm uninstall`、云资源销毁或卷清理前，必须先汇报影响范围并获用户明确批准。
