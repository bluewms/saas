# BlueWMS SaaS 测试套餐验收

2026-12-09 在 `CLOUD-ALI-BLUE`（`47.98.142.171`）的 `saas-staging` 环境完成。结论：仓库中的 30 个 BlueWMS/MuK 模块可以在同一个独立 SaaS 模板库中安装，模板已就绪。

本文记录首次组合安装验收。随后该模板已转为正式销售套餐，原 CRM 测试租户也已切换；当前价格、支付配置和备份位置见[上架记录](bluewms-sales.md)。

## 模板与版本

| 项目 | 实际值 |
| --- | --- |
| 套餐模板 | `BlueWMS Integration Test 20261209`，ID `2` |
| 部署 | ID `3`，远程 Operator ID `2`，状态 `done`（就绪） |
| 模板数据库 | `bluewms_saas_test_template_20261209`，位于 client-db |
| 套餐商品 | product.template ID `5`，未上架，`sale_ok=False` |
| BlueWMS 提交 | `0b9899449da2d9e3e3af56bad180068dbe12eb8b` |
| SaaS 运行提交 | `15212ac30e4762a321bda31f67f80b8ba2e0a887` |
| Odoo 镜像 | `bluewms-offline/odoo:20.0-20260926-amd64` |
| 同步脚本提交 | `b41b9c66a4ecf36d5d009b8da9298aaef1e047fc`，已推送到 SaaS main |

模板不安装 demo 数据。建库通过正常 SaaS 队列执行，作业 `11`（建库）、`12`（安装模块）、`13`（初始化）全部完成。未创建客户租户、合同或对外销售入口。

## 安装范围

17 个 BlueWMS 模块全部为 `installed`：

```text
blue_ai_client
blue_barcode_base
blue_barcode_extension
blue_barcode_inventory
blue_barcode_wcs
blue_config_asset
blue_erp_interface
blue_erp_inventory
blue_extension_contract
blue_stock_base
blue_stock_inventory
blue_stock_putaway
blue_stock_rules
blue_wcs_base
blue_wcs_extension
blue_wcs_protocol
blue_web_theme
```

13 个 MuK 模块全部为 `installed`：

```text
muk_ai
muk_ai_skills
muk_mcp
muk_web_appsbar
muk_web_chatter
muk_web_colors
muk_web_dialog
muk_web_group
muk_web_list_column
muk_web_list_mode
muk_web_refresh
muk_web_theme
muk_web_utils
```

连同 Odoo 和 SaaS 自动依赖共安装 85 个模块，包含 `web_responsive`；没有处于待安装、待升级或待卸载状态的模块。

## 组合检查

- 独立进程成功加载模板数据库的 registry，核对全部 30 个目标模块的安装版本与状态。
- 库存作业、盘库、WCS 请求、ERP 接口、扫码会话、配置资产及 AI 会话共 7 个模型的列表和表单视图生成成功，合计 14 次检查。扫码会话使用框架生成的默认视图。
- 菜单数据生成成功，结果包含 96 个条目。
- `web.assets_web` 和 `web.assets_web_dark` 的 CSS、JS、XML 资源打包成功，CSS 编译错误均为空。两套资源均包含 `web_responsive` 与 `muk_web_theme`，不是分别编译后推定可共存。
- 五个常驻容器保持健康。原 CRM 租户仍有 1 条商机、61 个已安装模块，未新增 BlueWMS/MuK 模块。

本轮验证安装、registry、组合视图与前端资源编译；浏览器视觉和交互、AI 云端连接、ERP 接口、PDA 及物理设备业务未在本轮验收。模板就绪不代表这些外部集成已经配置。

## 证据与复查

服务器证据均位于 `/srv/bluewms-saas/code-sync/`：

| 文件 | 内容 |
| --- | --- |
| `bluewms-package-evidence.json` | 模板、商品、队列、安装版本、视图、资源编译和原 CRM 状态 |
| `create-bluewms-package.py`、`create-bluewms-package.log` | 实际模板创建脚本和日志；创建脚本发现同名模板时会拒绝重复创建 |
| `verify-bluewms-template.py`、`verify-bluewms-template.log` | 组合检查脚本及最终成功日志 |

模板可保留用于后续克隆和业务验收。重新配置模块清单会触发模板重建；须确认没有依赖该测试模板的后续工作后再操作。
