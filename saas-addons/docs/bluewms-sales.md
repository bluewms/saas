# BlueWMS 套餐上架与 CRM 租户切换

2026-12-09，在 `CLOUD-ALI-BLUE` 的 `saas-staging` 环境，将已验证的 30 模块模板上架为 `BlueWMS 30 模块套餐`，并将原 CRM 测试租户切换为该套餐。

## 当前销售配置

| 项目 | 配置 |
| --- | --- |
| 销售页 | `https://parallelworldsport.com/price` |
| 套餐 | `BlueWMS 30 模块套餐`，saas.template ID `2` |
| 套餐商品 | product.template ID `5`，已上架、可销售 |
| 月付 / 年付套餐变体 | product.product ID `12` / `11`，套餐附加费均为 `0` |
| 用户月费 | `USD 100 / 用户 / 月` |
| 用户年费 | `USD 1,000 / 用户 / 年` |
| 首次试用 | 沿用现有首月免费规则，试用到期后按选择的周期计费 |
| 按钮 | 保留立即购买与首月免费试用入口 |
| CRM 单独销售 | 已取消销售资格、下架商品，并关闭单独应用展示 |

价格来自用户明确指定。保留按用户数累加的价格计算，不另收模块套餐费。原月付测试合同 ID `1` 已替换为 BlueWMS 套餐及 `USD 100` 的一用户月付行，原试用截止时间保持为 **2027-01-09 16:30:56（北京时间）**，没有重新延长试用期。

## 银行转账

用户在本轮要求先启用银行付款，因此恢复立即购买，启用 Wire Transfer（payment.provider ID `23`）的真实模式和网站可见性，支持 USD，等待人工核对到账后开通或续费。未自动将任何测试订单标记为已付款。

**公司尚未登记银行收款账户。** 当前转账说明提示客户联系销售获取正式收款信息，并使用订单付款参考号。后续须在公司银行账户中登记真实收款账户，再绑定到该支付提供商；不能以示例账号代替。支付方式可在结算中选择，不代表收款账户已配置或已完成真实转账。

## 原 CRM 租户

租户 ID `2`、数据库 `crmstage1209`、域名 `crmstage1209.parallelworldsport.com` 沿用，登录和合同关系保持。技术名称不表示仍提供 CRM 套餐。

切换前停止两个 Odoo 服务，分别备份管理库 `saas_master` 与租户库 `crmstage1209`，并备份配套 filestore。备份留在服务器私有目录：

```text
/srv/bluewms-saas/promotion-20261209/backup/
```

`evidence.json` 记录文件路径、大小、SHA-256、pg_restore 清单行数和附件归档成员数；已核查归档可读，未在本轮演练完整恢复。原 CRM 测试商机随 CRM 正常卸载从活动库移除，可从该备份恢复。

通过一次性 Odoo 容器在原租户安装全部 30 个 BlueWMS/MuK 模块，再正常卸载 `crm` 及反向依赖：`crm_mail_plugin`、`crm_sms`、`iap_crm`、`crm_iap_enrich`、`crm_iap_mine`。卸载前检查没有目标套餐模块依赖 CRM。两端 Odoo 服务恢复健康后，再更新商品、合同和销售配置。

原独立测试模板的部署 ID `3` 与模板数据库 `bluewms_saas_test_template_20261209` 继续用于该套餐；未重建模板。首次组合安装范围见[模板验收](bluewms-package-validation.md)。

## 运维证据

服务器 `/srv/bluewms-saas/promotion-20261209/` 保留备份清单、安装及卸载日志、上架脚本与结果、银行转账配置结果和核验记录。脚本包含本次环境的固定 ID，不应直接复用于其他部署。

Git 同步和逐库升级方法见[云端代码维护](cloud-code-sync.md)。销售价格、合同与支付配置保存在数据库，拉取 Git 不会重新设置这些值。
