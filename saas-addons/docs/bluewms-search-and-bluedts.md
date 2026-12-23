# BlueWMS 官网搜索与 BlueDTS 双域名规划

## 官网已采用的产品地址

| 产品 | 中文 | English | 旧路径 |
|---|---|---|---|
| BlueWMS+ | [定制与交付](https://www.bluewms.com/bluewms-plus) | [Custom WMS](https://www.bluewms.com/en/bluewms-plus) | /software |
| BlueWMS SaaS | [云端仓储](https://www.bluewms.com/bluewms-saas) | [Cloud WMS](https://www.bluewms.com/en/bluewms-saas) | /saas |
| WCSLink | [设备互联](https://www.bluewms.com/wcslink) | [Equipment control](https://www.bluewms.com/en/wcslink) | /wcs-link |
| BlueDTS | [仿真选型与采购](https://www.bluewms.com/bluedts) | [Simulation software](https://www.bluewms.com/en/bluedts) | /blue-dts |

保留旧路径和 /en 前缀版本的 301，保留查询参数。中文为默认语言。主页、产品目录和价格页通过站内链接连接四个产品。价格、币种取当前网站价目表，月付展示一个用户或一个场景，买断展示一套软件、不含现场服务。定价页仍是最终报价入口。

## BlueDTS 后续工作

| 入口 | 职责 | 搜索处理 |
|---|---|---|
| [BlueWMS 产品页](https://www.bluewms.com/bluedts) | 面向集成商、企业和采购人员介绍方案，讨论与 WMS/WCS 的联动，提供 SaaS 和本地部署购买入口 | 每种语言使用自身规范网址，保留独立内容。附主站试用链接和国内加速链接 |
| [bluedts.com](https://bluedts.com/) | 产品独立官网和应用。后续重点提供可公开阅读的产品指南、模型库、示例及版本说明 | 为公开内容提供服务端输出的中英文正文、规范网址、双向语言链接、站点地图和独立的抓取策略 |
| [dts.bluewms.com](https://dts.bluewms.com/) | 同一产品的国内加速服务，用户可直接打开 | 与主站内容相同的公开页面逐页声明对应主站同语言 URL 为 canonical，不做强制跳转。不要把加速域名当成一种语言。登录、项目和客户场景须鉴权且不纳入地图 |

本次仅上线 www.bluewms.com。检查时另外两个站点的初始 HTML 主要是应用加载界面，尚未在这两个站点发布搜索配置。计划按以下顺序推进。

1. 在独立站提供无需登录、无需等待三维引擎加载的介绍和示例。保留现有进入应用、限流和项目访问方式。独立站回链到 BlueWMS 的购买页，并以稳定链接连接技术文章。
2. 先发布一组可复核的中英文资料。模型库列明设备尺寸、速度、转弯半径、充电和负载参数的定义、单位、适用版本和数据来源。明确哪些是样例值，哪些来自真实设备。
3. 用脱敏场景写一篇 AGV 数量验证案例。固定班次、订单、地图、停靠时间和充电条件，逐组报告车辆数、准时率、等待分位数和拥堵点。说明仿真假设和限制。再写一篇用 WCSLink 事件回放交接等待的教程。跨产品比较采用可复核的同一任务，避免虚构测试结果。
4. 同步国内加速站的标题和规范链接，保留国内访问性能。检查实际页面的 HTTPS、首屏正文及静态资源可用性。不要公开用户数据、控制台或包含访问令牌的链接。
5. 在有站点所有权的搜索管理平台提交正式站地图。按域名和语言跟踪发现、收录、规范网址、品牌词、非品牌问题、试用和询价转化。每月复查 AI 回答中可核验的引用链接及价格准确性。能抓取不保证收录或获得引用。

## 维护与验收

- 仅在官网管理库安装 bluewms_website_seo。备份数据库、附件、配置和旧提交，在隔离副本先验证。发布时在停用 HTTP 和定时任务的 Odoo shell 运行 scripts/publish-bluewms-seo.py，保留现有翻译、博客时间及自定义模板。脚本只适用于本项目指定的管理库或验证副本。
- [抓取规则](https://www.bluewms.com/robots.txt) 允许公开内容的通用抓取，管理、账户和结算路径继续限制。爬虫规则不能代替登录授权。[双语地图](https://www.bluewms.com/sitemap.xml) 动态生成。[产品摘要](https://www.bluewms.com/llms.txt) 仅为辅助索引，修改产品介绍后同步复核。
- 新建站点或修改栏目时，核对网站和基础 URL、菜单与正文链接、301、canonical、hreflang、结构化数据、定价、登录与试用。不要将旧测试域名的全部子域名统一重定向，保留已有租户。
- [Google 多语言网页说明](https://developers.google.com/search/docs/specialty/international/localized-versions) · [重复页面的规范网址](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) · [OpenAI 搜索爬虫](https://developers.openai.com/api/docs/bots)

### 跨域缓存回归

使用未登录、无查询参数的 GET 请求，依次访问测试站、正式站、测试站和正式站的同一路径。检查首页、/bluedts 和 /bluewms-plus 的中英文版本。测试站应始终带 noindex，正式站应始终可索引并带双向语言链接。Odoo 默认页面缓存键未区分主机，官网模块只允许正式域名使用这份缓存。带查询参数的请求会绕开缓存，不能单独用于这项检查。
