# Current pricing update: 2026-12-10

New quotations use a base fee plus user subscriptions, in USD or CNY at fixed 1:6.
See [catalog and pricing](bluewms-catalog-pricing.md). The record below describes
the previous 2026-12-09 release; its per-user-only prices are superseded for new orders.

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

## 导航兼容与最终核验

实际浏览器启动时发现 `web_responsive` 与 `muk_web_theme` 都替换 `web.NavBar.AppsMenu` 的 Dropdown。后应用的模板找不到节点，造成空白页；安装成功、资源包生成成功都不能发现这个浏览器运行时冲突。

增加自动安装的桥接模块 `saas_muk_web_responsive`，仅在两个主题同时安装时接管组合：移除 OCA 的应用菜单组件、偏好入口和对应样式，使用 MuK 的应用菜单与侧栏，保留 OCA 其他增强。兼容模块已装入现有租户及套餐模板。30 个目标模块保持安装；含全部依赖和兼容模块，现有租户共 93 个模块，模板库共 86 个模块。

最终浏览器复测通过：

- 公网只展示 BlueWMS 套餐卡片，不再展示 CRM 单独应用。
- 一用户月付/年付显示 USD 100 / 1,000，三用户为 USD 300 / 3,000。
- 立即购买可进入对应年度商品购物车；未提交实际支付。
- 首月免费入口进入绑定模板 ID `2` 的注册页；该检查未重复提交新用户。
- 原门户用户能单点登录原租户，并打开 BlueWMS 库存看板；页面异常和 console error 检查均为空。
- 两个模板资源包重新生成，CSS 编译无错误；五个常驻容器健康。

兼容代码随 SaaS 提交 `0d4e1b42808b62d8963c55f0f7373699872485bb` 部署。后续新租户从已升级模板继承兼容模块，或在首次组合安装时自动安装。未配置银行账户和未完成实际转账的限制仍如上所述。

## 运维证据

服务器 `/srv/bluewms-saas/promotion-20261209/` 保留备份清单、安装及卸载日志、上架脚本与结果、银行转账配置结果和核验记录。脚本包含本次环境的固定 ID，不应直接复用于其他部署。

Git 同步和逐库升级方法见[云端代码维护](cloud-code-sync.md)。销售价格、合同与支付配置保存在数据库，拉取 Git 不会重新设置这些值。

## 网站首页

建站向导完成后，已移除 Nginx 中 `location = / { return 302 /price; }` 的旧入口规则。根路径 `/` 现在交给 Odoo 显示新建首页，销售入口仍为 `/price`。Nginx 配置测试及公网首页、销售页、HTTP 转 HTTPS、www 归一化检查通过。修改前的配置保存在 `/srv/bluewms-saas/homepage-fix-20261209/`，后续部署不要恢复该根路径跳转。

网站已启用 English (US) 和简体中文，默认语言仍为英文。此前系统虽已安装 `zh_CN`，网站的语言列表只有英文，导致 `/zh_CN/contactus` 返回 404；添加中文到网站语言后，中文联系页、首页和价格页均返回 200。配置变更及检查记录保存在 `/srv/bluewms-saas/website-language-fix-20261209/`。新建页面的英文模板文案仍需单独翻译，启用语言不会自动翻译用户创建的内容。
