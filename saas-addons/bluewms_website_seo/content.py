"""Localized editorial content. Prices come from the public catalog, never from this file."""

REDIRECTS = {
    '/software': '/bluewms-plus',
    '/saas': '/bluewms-saas',
    '/wcs-link': '/wcslink',
    '/blue-dts': '/bluedts',
}

# Name, public image, offer codes.
PRODUCTS = {
    '/bluewms-plus': ('BlueWMS+', 'first-light', ('wms-local',)),
    '/bluewms-saas': ('BlueWMS SaaS', 'warehouse', ('wms',)),
    '/wcslink': ('WCSLink', 'transport', ('wcs-local',)),
    '/bluedts': ('BlueDTS', 'digital-twin', ('dts', 'dts-local')),
}

# Title, description and pairs of visible questions and answers.
ZH = {
    '/': ('BlueWMS | 智能仓储管理、设备互联与工厂物流仿真',
          '宁波宝蓝物流科技有限公司为集成商、设备厂商和企业提供仓储管理软件、AI 规则定制、设备互联和三维仿真。从 BlueDTS 方案验证到 BlueWMS 与 WCSLink 现场执行。'),
    '/products': ('BlueWMS 产品 | 仓储管理、设备控制与数字孪生',
                  '比较 BlueWMS+、BlueWMS SaaS、WCSLink 和 BlueDTS，了解各自适用的业务场景、部署方式与协作关系。'),
    '/bluewms-plus': (
        'BlueWMS+ | 面向合作伙伴的 WMS 定制开发与本地部署',
        'BlueWMS+ 为自动化集成商和设备厂商提供仓储管理系统定制、ERP 对接和现场部署支持。合作伙伴可用自然语言起草上架、条码和接口规则。',
        ('哪些项目适合 BlueWMS+？', '客户要求在自有服务器部署，或需要把 ERP 单据、设备协议和特殊作业流程接在一起时，可由合作伙伴牵头，宝蓝团队参与开发、联调和现场交付。'),
        ('AI 如何参与定制？', '例如，输入“同批次物料优先放在相邻库位”。AI 协助生成上架规则草案，项目团队再用满库、混批等情况验证，审核后发布。'),
        ('给项目报价前需要准备什么？', '准备一份典型出入库单据、仓库布局图和接口清单。软件按套采购，现场服务按整个订单的总天数另计，无需到场可选 0 天。'),
    ),
    '/bluewms-saas': (
        'BlueWMS SaaS | 支持 AI 规则定制的云端仓储管理系统',
        '用 BlueWMS SaaS 管理收货、上架、库存、拣货和发运。30 个模块按用户订阅，支持按月或按年购买，首月免费申请由后台审核。',
        ('标准 SaaS 能适配不同仓库的规则吗？', '可以用自然语言描述上架策略、条码解析、ERP 对接、WCS 任务和设备协议这五类需求。AI 生成草案后，由团队结合实际数据验证和发布。'),
        ('怎么计算订阅费用？', '每个工作空间收取基础费，再加上用户数乘以每用户单价。价格页可选择月付或年付，调整人数后即可查看总价。'),
        ('申请首月免费后，何时可以登录？', '填写工作空间的子域名前缀并提交申请。团队审核通过并开通后，即可通过专属的 .bluewms.com 地址登录。'),
    ),
    '/wcslink': (
        'WCSLink | WMS 与 AGV、输送线及提升机的任务协同',
        'WCSLink 将仓储任务拆分为设备动作，连接 AGV、输送线与提升机，并把执行状态反馈给 WMS。支持本地部署和项目联调。',
        ('WMS 和 WCSLink 如何分工？', '例如，一托货要从库区送到产线。WMS 决定送什么、送到哪里，WCSLink 协调车辆取货、输送线接驳和到位反馈。'),
        ('现有设备能接入吗？', '需要核对设备控制器、通信协议、任务指令和异常状态清单。先用一条实际搬运路径验证下发、确认、超时和恢复流程。'),
        ('如何配合 BlueDTS 验证方案？', '联调时可将任务和设备事件映射到三维场景，观察车辆等待、交接和拥堵位置。可用信号和反馈精度取决于现场接口。'),
    ),
    '/bluedts': (
        'BlueDTS | 工厂物流三维仿真、AGV 调度验证与数字孪生',
        'BlueDTS 是仓库与工厂物流仿真软件。用三维场景比较仓库布局、AGV 数量、搬运路线和产线节拍，支持与 BlueWMS、WCSLink 联动。可在线试用或本地部署。',
        ('如何用 BlueDTS 估算 AGV 数量？', '导入或搭建厂房布局，设置一个班次的搬运任务、取放时间、车速和充电条件。保持任务不变，逐次增加车辆，比较准时送达率、排队时间和拥堵位置。'),
        ('方案仿真和数字孪生有什么区别？', '规划阶段可用同一组订单比较两套布局。投产后，若现场接口已接通，可以把 BlueWMS 任务、WCSLink 事件和车辆位置映射到模型，回看物料在哪个环节等待。'),
        ('试用前需要准备什么？', '先选一条从库位到工位的路线，准备平面图、设备尺寸和典型订单。SaaS 按场景订阅，也可选择本地部署。国内用户可从加速入口进入同一产品。'),
    ),
    '/price': ('BlueWMS 价格 | SaaS 订阅、本地部署与现场服务',
               '按用户或场景计算 SaaS 订阅费用，比较 BlueWMS+、BlueDTS+ 和 WCSLink 本地部署价格。中国区可用人民币订购，其他地区按美元订购。'),
    '/blog': ('BlueWMS 博客 | 仓储案例、产品与技术文章',
              '查看 BlueWMS、WCSLink 和 BlueDTS 的产品更新、自动化仓库交付案例、接口说明和仿真方法。'),
    '/contactus': ('联系宝蓝 | BlueWMS 与 BlueDTS 项目及合作咨询',
                   '联系宁波宝蓝物流科技有限公司，讨论仓储软件定制、集成商合作、工厂仿真、设备联调和云端订阅。'),
}

EN = {
    '/': ('BlueWMS | Warehouse management, automation and factory simulation',
          'Ningbo Blue Logistics Technology helps integrators and warehouse teams test layouts in BlueDTS, manage stock with BlueWMS and connect equipment through WCSLink.'),
    '/products': ('BlueWMS products | WMS, equipment control and digital twins',
                  'Compare BlueWMS+, BlueWMS SaaS, WCSLink and BlueDTS by workflow, deployment model and role in warehouse automation.'),
    '/bluewms-plus': (
        'BlueWMS+ | Custom warehouse software for integration partners',
        'Deliver an on-premises WMS with ERP integration, AI-assisted rule design and on-site commissioning support for integrators and equipment manufacturers.',
        ('When should a partner choose BlueWMS+?', 'Choose BlueWMS+ when a customer needs to run on their own servers or combine ERP documents with equipment protocols and custom workflows. Your team leads delivery, with our engineers supporting development and commissioning.'),
        ('How does AI help with customization?', 'Describe a rule such as “Keep pallets from the same lot in adjacent bins.” AI drafts the putaway logic. Your team checks full bins and mixed lots before approving it for use.'),
        ('What do we need for an estimate?', 'Bring a sample inbound or outbound order, a layout and an interface list. Software is priced per license. On-site service is billed separately for the total days in the order. Select zero days for software only.'),
    ),
    '/bluewms-saas': (
        'BlueWMS SaaS | Cloud warehouse management with AI-assisted rules',
        'Manage receiving, putaway, inventory, picking and shipping with 30 modules. Subscribe monthly or annually per user and apply for a free first month.',
        ('Can we adapt the cloud WMS to our warehouse?', 'Describe putaway, barcode parsing, ERP integration, WCS tasks or device protocols in plain language. AI drafts a rule for your team to test and approve.'),
        ('How do you calculate the subscription?', 'Each workspace has a base fee plus a charge for each user. Choose monthly or annual billing and adjust the user count on the pricing page to see your total.'),
        ('When can we sign in after applying?', 'Enter a workspace prefix and submit your request. Once our team approves and provisions the workspace, sign in at your dedicated .bluewms.com address.'),
    ),
    '/wcslink': (
        'WCSLink | Connect WMS tasks to AGVs, conveyors and lifts',
        'Coordinate warehouse equipment, track handoffs and report completion to the WMS. WCSLink supports on-premises deployment and integration testing.',
        ('What does WCSLink do alongside a WMS?', 'For a pallet moving to a production line, the WMS specifies what to move and where. WCSLink coordinates vehicle pickup, conveyor handoff and arrival confirmation.'),
        ('Can we connect existing equipment?', 'Start with the controller specifications, protocols, commands and fault states. Test one transport route for dispatch, acknowledgment, timeout and recovery.'),
        ('How can we use WCSLink with BlueDTS?', 'During integration, map tasks and equipment events to a 3D scene to see where vehicles wait and where handoffs slow down. Signal availability and detail depend on the site interfaces.'),
    ),
    '/bluedts': (
        'BlueDTS | 3D factory logistics simulation and warehouse digital twins',
        'Compare warehouse layouts, AGV fleet sizes, material flows and production cycles in BlueDTS. Connect BlueWMS and WCSLink for a digital twin. Try online or deploy on site.',
        ('How can I estimate the number of AGVs?', 'Model the layout and one shift of transport tasks. Set handling times, speeds and charging constraints. Add vehicles one at a time under the same workload and compare on-time deliveries, queues and congestion.'),
        ('How does a simulation become a digital twin?', 'During planning, run the same orders through two layouts. Once site interfaces are connected, map BlueWMS tasks, WCSLink events and vehicle positions to the model to trace delays in operation.'),
        ('What should I bring to a trial?', 'Start with one route from storage to a workstation, a floor plan, equipment dimensions and typical orders. Subscribe per scene or deploy on site. The mainland China access point opens the same product.'),
    ),
    '/price': ('BlueWMS pricing | SaaS plans, on-premises licenses and service',
               'Calculate subscriptions by user or scene and compare on-premises licenses for BlueWMS+, BlueDTS+ and WCSLink. Order in CNY in China or USD elsewhere.'),
    '/blog': ('BlueWMS blog | Warehouse projects, product news and engineering',
              'Explore BlueWMS, WCSLink and BlueDTS releases, warehouse automation projects, integration guides and simulation methods.'),
    '/contactus': ('Contact BlueWMS | Integration partnerships and project inquiries',
                   'Talk to Ningbo Blue Logistics Technology about custom WMS delivery, warehouse simulation, equipment integration and cloud subscriptions.'),
}
