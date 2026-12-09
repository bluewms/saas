# 云端 SaaS 与 BlueWMS 代码

核验日期：2026-12-09。服务器 `CLOUD-ALI-BLUE`（`47.98.142.171`），Compose 项目 `saas-staging`。当前沿用标准 Odoo 20 镜像，BlueWMS 作为第三方 addon 加载。

## 实际目录与挂载

| 宿主机 Git 工作区 | Docker 位置 | 服务 |
| --- | --- | --- |
| `/srv/bluewms-saas/repo/saas-addons` | `/mnt/extra-addons` | master、client |
| `/srv/bluewms-saas/repo/access-addons` | `/mnt/access-addons` | client |
| `/srv/bluewms-saas/repo/oca-web` | `/mnt/oca-web` | client |
| `/srv/bluewms-saas/repo/oca-queue` | `/mnt/queue-addons` | master |
| `/srv/bluewms-saas/repo/oca-contract` | `/mnt/oca-contract` | master |
| `/srv/bluewms-saas/repo/oca-server-auth` | `/mnt/oca-server-auth` | master |
| `/srv/bluewms-saas/bluewms` | `/mnt/bluewms-addons` | client |

上述挂载均只读。BlueWMS 和 SaaS 是独立 Git 仓库；宿主机代码更新后直接体现在挂载内，无需 `docker cp` 或重建镜像。Odoo 官方运行代码来自镜像，本机相邻 `odoo20` 目录不参与挂载。

BlueWMS 使用 [compose.bluewms.yaml](../compose.bluewms.yaml)。云端副本位于 `repo/saas-addons/.saas-dev/compose.bluewms.yaml`；`/srv/bluewms-saas/staging.sh` 设置 `SAAS_BLUEWMS_ADDONS` 并加载此 overlay。只向 client 加载业务模块；管理端通过套餐模板中的模块技术名调度安装，无需安装仓储模块。

本次同步 BlueWMS 提交 `0b9899449da2d9e3e3af56bad180068dbe12eb8b`，来自本机已提交的回归分支；该提交比当时 GitHub main `5f3fc05a87bf3aeb0fb2e4a265f1fc779c9a2a68` 多一个测试提交。SaaS 保持云端原提交 `15212ac30e4762a321bda31f67f80b8ba2e0a887`。

## 后续代码同步

服务器首次部署因 GitHub 直连超时而使用 bundle。两个仓库的 `origin` 均指向对应 GitHub 仓库，SaaS 原始 bundle remote 保留为 `bootstrap`。日常可以在开发机获取 Git 提交，再通过 SSH 传送完整 Git bundle，服务器无需直连 GitHub。

在本机 `saas` 仓库根目录运行：

```sh
export SAAS_CLOUD_SSH_CONFIG=/Users/langmac1/Documents/Codex/2026-12-09/cloud-ali-blue-saas/ssh_config

# 同步本机 BlueWMS HEAD 的已提交版本。
./saas-addons/scripts/sync-cloud-code.sh bluewms HEAD

# 同步已获取的 SaaS main 提交。
git fetch origin main
./saas-addons/scripts/sync-cloud-code.sh saas origin/main
```

默认仅传输到服务器 Git 对象库，已有工作区继续使用原提交。首次导入一个全新工作区时会创建初始检出。脚本要求源工作区干净；先提交需要同步的修改。`HEAD` 对 BlueWMS 指相邻 `bluewms` 仓库；可用 `SAAS_BLUEWMS_SOURCE` 指定其他绝对路径。SSH 主机别名可通过 `SAAS_CLOUD_HOST` 更改，配置文件和凭据留在各机器的私有目录。

确认变更只需代码重载、无需数据库升级时，用 `--activate` 启用：

```sh
./saas-addons/scripts/sync-cloud-code.sh bluewms HEAD --activate
./saas-addons/scripts/sync-cloud-code.sh saas origin/main --activate
```

启用时按完整提交号检出，停止并重启相应服务，然后等待健康检查：BlueWMS 对应 client；SaaS 对应 master 和 client。已启用的同一提交不会重复重启。服务器工作区有本地修改时拒绝切换，记录保存在 `/srv/bluewms-saas/code-sync/`。检出使用可供容器用户读取的源码权限。脚本不设定时任务。

client 的所有租户共用同一套代码和进程。启用版本会短暂中断该服务中的全部租户；需要不同客户使用不同代码版本时，应另建 client 服务及独立工作区。

## 数据库升级

Git 同步不更新租户数据库中的字段、视图或已安装模块状态。涉及这些变化时，先停止写入并备份相同时点的数据库与 filestore，再在隔离副本验收。实际变更窗口内先同步（不带 `--activate`）、停止相关服务、检出目标提交，逐库运行所需模块升级，全部成功后才启动服务。

升级某个租户的命令形态如下；模块首次安装用 `--init`，已有模块升级用 `--update`。必须替换数据库名和模块列表，不得对所有租户运行 `--update=all`。

```sh
cd /srv/bluewms-saas/repo/saas-addons
. /srv/bluewms-saas/staging.sh
staging_compose stop client
# 此时在 /srv/bluewms-saas/bluewms 检出已同步且验收过的完整提交号。
staging_compose run --rm --no-deps client \
  --database=目标租户库 --db-filter='^目标租户库$' \
  --update=本次涉及的模块 --stop-after-init --no-http --max-cron-threads=0
# 仅在所有受影响数据库升级成功后执行：
staging_compose up -d --no-deps --wait client
```

模板库也要升级或重建，后续新租户才会获得新结构。重建模板不会升级已经克隆出来的租户。代码回退不回退数据库和业务数据；升级失败保留停止状态，检查日志并使用对应的备份恢复方案。

## 后续 BlueWMS 套餐

SaaS 已有 `saas.template.is_package`、`template_module_ids`、月/年价格和远程模板部署，可组合多个模块。后续创建独立 BlueWMS 模板，在其中安装所需业务模块并等待部署就绪，再配置套餐销售。

套餐可按以下能力组合，Odoo 会递归安装其声明的依赖。本轮测试模板选择仓库中的全部 30 个 BlueWMS/MuK 模块。

| 能力 | 套餐主要模块 |
| --- | --- |
| 库存、保护、盘库、上架 | `blue_stock_base`、`blue_stock_rules`、`blue_stock_inventory`、`blue_stock_putaway` |
| 条码与盘库 | `blue_barcode_base`、`blue_barcode_inventory`、`blue_barcode_extension` |
| WCS 与设备 | `blue_wcs_base`、`blue_wcs_extension`、`blue_wcs_protocol`、`blue_barcode_wcs` |
| ERP | `blue_erp_interface`、`blue_erp_inventory` |
| AI 与界面 | `blue_ai_client`、按需选择 `muk_ai_skills`、`blue_web_theme`、`muk_web_theme` |

当前 SaaS 的 `saas_expiration` 会强制给客户模板安装 `web_responsive`。本轮已验证它与 MuK 主题同装，以及浅色、深色资源包编译；导航布局和浏览器交互还需单独验收。AI 云端连接、知识权限、ERP 和设备参数也要按客户配置，Git 挂载不能代替这些配置。

独立模板 ID 为 `2`，部署 ID 为 `3`，数据库为 `bluewms_saas_test_template_20261209`。首次验收时 30 个目标模块全部安装成功，连同 Odoo 和 SaaS 依赖共安装 85 个模块；部署为就绪，无待安装或待升级模块。具体版本、检查范围和证据位置见[测试套餐验收](bluewms-package-validation.md)。随后按用户要求上架为 `BlueWMS 30 模块套餐`，原 CRM 测试租户已备份并切换，当前销售和支付配置见[上架记录](bluewms-sales.md)。

只读检查器 [check-mounted-addons.py](../scripts/cloud/check-mounted-addons.py) 可通过标准输入在 client 内运行。服务器检查结果与前后基线保存在 `/srv/bluewms-saas/code-sync/`。
