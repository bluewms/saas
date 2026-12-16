"""Publish one bilingual product article from the master Odoo shell.

Use after upgrading bluewms_saas_website. Keep subsequent editorial changes
and the original publication date intact when a release is retried.
"""
import json
from html import escape

from odoo import fields
from odoo.tools.translate import html_translate


TITLE = (
    "Introducing BlueDTS: simulate your factory before the first delivery",
    "BlueDTS 发布｜让未来的工厂，先在模型里运转",
)
SUMMARY = (
    "Follow a pallet from storage to assembly. See how a 3D model helps compare routes, size a fleet and investigate delays after launch.",
    "跟随一托物料从仓库走到装配线，看看如何用三维模型比较路线、选择车辆，并在投产后追查等待原因。",
)
# Both languages share the same HTML structure for native Odoo translation.
STORY = [
    ("p", "An assembly station is waiting for parts. A delivery vehicle is already outside the work cell, but the previous pallet still occupies the handoff point. Would another vehicle get the parts there any sooner?",
     "装配线在等料。送料车已经到了工位门口，上一托空料架却还占着交接位。这时再添一台车，物料就能更快送到吗？"),
    ("p", "We built BlueDTS to help manufacturing teams and automation partners answer questions like this before equipment arrives. The platform brings factory layout, logistics simulation and digital twins into one 3D model. Here is how we would investigate that delivery.",
     "宝蓝推出 BlueDTS 智慧工厂规划、仿真与数字孪生平台，让制造企业与自动化集成商能在设备进场前，先把这类问题跑一遍。我们用一个线边配送场景，看看同一座三维工厂如何从方案评审一直用到投产之后。"),
    ("h2", "Start with the handoff point", "先看一托货能不能放得下"),
    ("p", "Start with a floor plan. Mark the columns, racks, workstations and vehicle aisles. Switch to 3D to check what a line on the drawing might miss. Can the forks reach the pallet? Does a loaded rack clear the shelf above it? Can the vehicle turn after unloading?",
     "从厂房平面图开始，标出立柱、货架、工位和车辆通道，切到三维视角看几个容易被平面图忽略的细节。货叉从哪个方向伸入？货物加上托盘会不会超出层板净高？车辆卸货后有没有足够的转弯空间？"),
    ("p", "The BlueDTS library includes racks, pallets, bins, production machines, conveyors and vehicles. Set shelf heights individually or rotate the pickup position at a machine. If a lift robot carries a mobile rack, the goods on each shelf travel with it. Teams can also organize their own models separately.",
     "BlueDTS 的系统模型库涵盖货架、托盘、料箱、机加设备、输送线和搬运车辆。设计人员可以逐层调整移动货架的层高，或把机床边的取放方向旋转 90 度。潜伏顶升车搬走整架时，各层货物随架移动。企业导入的自有模型可以单独分类管理。"),
    ("figure", "Three models from the BlueDTS library. A lift robot, an automated stacker and a charging station.",
     "BlueDTS 系统模型库选例，依次为潜伏顶升机器人、无人堆高车和充电站。"),
    ("h2", "Replay the same shift three ways", "用同一班订单，跑三种方案"),
    ("p", "Hold the initial stock, order sequence, machine cycle times and vehicle speeds constant. Run a baseline shift, then repeat it twice. On the second run, add a vehicle. On the third, return to the original fleet and add a buffer for empty racks beside the line.",
     "固定初始库存、订单顺序、生产节拍和车辆速度。第一轮按原有布局运行，第二轮只增加一台车，第三轮恢复原有车数，在装配线旁增加一个空架缓存位。"),
    ("p", "Compare when the station runs out of parts, how long vehicles wait at the handoff and where queues form. If vehicles arrive on time but cannot unload, test the empty-rack return path first. If most of the delay occurs in transit, look at route length and fleet size. This is an illustrative comparison. Actual results depend on the site and its operating data.",
     "记录每轮的工位缺料时长、车辆到站后的等待时间，以及队列出现的位置。如果车总能准时到达却无法卸货，先检查空架回收路线。若时间主要花在途中，再看行驶距离和车辆数量。这里演示的是对比方法，实际结论要用现场数据验证。"),
    ("h2", "Take the model into the design review", "带着运行过程去评审"),
    ("p", "Show the instant the queue begins, then compare the alternative layout. Use the model to prepare equipment lists, storage capacity estimates and workflow descriptions for the proposal. Operations, engineering and purchasing can review the assumptions together.",
     "在评审会上，把场景停在队列刚刚出现的那一刻，再切换到调整后的方案。利用模型整理设备清单、库容估算和作业流程，补进项目方案书。生产、工程与采购团队可以对着同一段过程，核对每个选型依据。"),
    ("h2", "Four products for one partner project", "四款产品，怎样支持伙伴交付一个项目"),
    ("p", "Ningbo Blue Logistics Technology builds software for intelligent warehouses and factory logistics around two core products, BlueWMS and BlueDTS. We work with integrators, equipment suppliers and solution partners to deliver flexible logistics and manufacturing systems for their customers.",
     "宁波宝蓝物流科技有限公司专注于智能仓储与工厂物流数字化，以 BlueWMS 与 BlueDTS 为核心，融合人工智能、自动化设备互联、三维仿真与数字孪生技术。我们把合作伙伴放在产品与交付的中心，让集成商、设备商和方案商能够为自己的客户提供从整厂规划到投产优化的完整方案。"),
    ("p", "In this example, the partner uses BlueDTS to compare layouts with the customer. If the site needs a custom production interface or a specific returns workflow, our BlueWMS+ team develops and commissions it with the partner. For a faster cloud rollout, BlueWMS SaaS provides a subscription workspace. Both options support AI-assisted customization of warehouse rules.",
     "以这条装配线为例，伙伴先用 BlueDTS 与客户一起比较布局。若要开发专用生产接口或定制空架回收流程，BlueWMS+ 团队可以协助开发和现场部署。若客户希望先从云端开仓，则可选用 BlueWMS SaaS 订阅。两种方式都支持用自然语言描述业务规则，由 AI 生成草案，再由项目团队验证和发布。"),
    ("p", "WCSLink connects those decisions to equipment. When the station releases an empty rack, the equipment acknowledgement can trigger the next delivery. The partner can demonstrate that handoff to the customer before commissioning and check the same sequence during acceptance testing.",
     "WCSLink 负责衔接设备执行。比如先等工位发出空架移走的回执，再下发送入下一托物料的任务。伙伴可以在实施前向客户演示这个交接过程，联调验收时再按同一顺序逐项核对。"),
    ("h2", "Keep the model after commissioning", "投产后，继续用这座三维工厂"),
    ("p", "With project interfaces configured, BlueWMS supplies warehouse orders, WCSLink connects equipment tasks and acknowledgements, and BlueDTS displays positions and events in context. A planner can follow the path of a late delivery and compare the actual handoff with the original simulation.",
     "完成项目接口配置后，BlueWMS 提供仓储业务单据，WCSLink 连接设备任务和执行回执，BlueDTS 把位置与事件还原到三维场景。再遇到线边缺料，就能沿着任务回看车辆在哪里停留，将实际交接过程与原先的仿真方案对照。"),
    ("p", "BlueDTS is available for testing. The test site limits requests per IP. For a first review, bring a floor plan, a list of equipment and the order sequence from a typical shift.",
     "BlueDTS 现已开放测试，测试站按 IP 限流。第一次评估时，可以从一张厂房平面图、一份设备清单和一个典型班次的订单开始。"),
]
ASSETS = "/bluewms_saas_website/static/img/"


def article(lang):
    i = int(lang == "zh_CN")
    parts = ['<section class="s_text_block o_blue_site_story" data-snippet="s_text_block"><div class="container">']
    for tag, en, zh in STORY:
        text = escape((en, zh)[i])
        if tag == "figure":
            models = ''.join(f'<img src="{ASSETS}{name}.webp" alt="" width="1000" height="650" loading="lazy"/>'
                             for name in ("lift", "fork", "station"))
            parts.append(f'<figure><div>{models}</div><figcaption>{text}</figcaption></figure>')
        else:
            parts.append(f'<{tag}>{text}</{tag}>')
    product = ("Explore BlueDTS", "了解 BlueDTS")[i]
    contact = ("Talk to the team", "联系宝蓝团队")[i]
    parts.append(f'<p><a href="/blue-dts">{product} →</a>　<a href="/contactus">{contact} →</a></p></div></section>')
    return dict(name=TITLE[i], subtitle=SUMMARY[i], teaser_manual=SUMMARY[i],
                content=''.join(parts), website_meta_title=TITLE[i], website_meta_description=SUMMARY[i])


def publish(env):
    blog = env.ref('bluewms_legacy_blog.blog_32')
    assert blog.website_id and blog.with_context(lang='en_US').name == 'Products'
    key = 'bluewms_editorial.bluedts_launch'
    post = env.ref(key, raise_if_not_found=False)
    if not post:
        values = article('en_US')
        values.update(blog_id=blog.id, author_id=blog.website_id.company_id.partner_id.id,
                      is_published=False, cover_properties=json.dumps({
                          'background-image': f'url({ASSETS}digital-twin.webp)',
                          'opacity': '0.48', 'resize_class': 'o_record_has_cover o_half_screen_height',
                      }))
        post = env['blog.post'].with_context(lang='en_US', tracking_disable=True).create(values)
        chinese = article('zh_CN')
        def get_terms(body):
            strings = []
            html_translate(strings.append, body)
            return strings

        terms = dict(zip(get_terms(post.content), get_terms(chinese.pop('content')), strict=True))
        post.with_context(lang='zh_CN').write(chinese)
        post.update_field_translations('content', {'zh_CN': terms})
        env['ir.model.data']._update_xmlids([dict(xml_id=key, record=post, noupdate=True)])
        # Website publication only. Do not broadcast to blog subscribers.
        post.with_context(skip_publish_post_process=True).write({
            'published_date': fields.Datetime.now(), 'is_published': True,
        })
    assert post.blog_id == blog and post.active and post.is_published and post.published_date
    for index, lang in enumerate(('en_US', 'zh_CN')):
        version = post.with_context(lang=lang)
        assert version.name == TITLE[index]
        assert all(row[index+1] in version.content for row in STORY if row[0] == 'h2')
        assert 'lift.webp' in version.content and 'href="/blue-dts"' in version.content
        print('BLUEDTS', lang, version.id, version.website_url)
    env.cr.commit()


publish(env)
