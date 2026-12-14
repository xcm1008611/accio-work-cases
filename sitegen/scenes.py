"""业务环节下面的细分场景：每个环节再分成几类，案例库里选了环节之后可以接着选。

怎么分：拿案例的中文标题、英文标题（中文全文的案例再加摘要）从上往下对，先对上哪条算哪条，
都对不上的归到最后的“综合”。所以写得具体的规则放前面，宽的放后面。
案例 JSON 里写了 "scene": "<id>" 的，以写的为准。
"""
import re

# (id, 名字, 规则)。规则是正则，英文一律小写。
RULES = {
    "research": [
        ("compete", "竞品分析", r"竞品|竞争|对手|对标|同行|competitor|competitive|benchmark|rival"),
        ("pick", "选品找款", r"选品|选款|蓝海|爆品|爆款|热销|新品|潜力|product (selection|pick|research|sourcing|opportunit)|blue.ocean|hot.s(ale|elling)|best.?sell|winning|niche|product ideas?"),
        ("price", "定价利润", r"定价|价格|利润|毛利|成本|pricing|price|profit|margin|\bcost"),
        ("comply", "合规准入", r"合规|认证|准入|关税|法规|侵权|专利|compliance|certif|tariff|regulat|patent"),
        ("market", "市场调研", r"趋势|热点|流行|trend|forecast|市场|行业|调研|可行性|报告|买家声音|用户声音|market|industry|research|feasibility|report|voc\b|survey"),
        ("plan", "出海策略", r"策略|战略|规划|方案|品牌|出海|出口|打法|计划|strategy|playbook|\bplan|brand|export|launch|roadmap"),
    ],
    "listing": [
        ("title", "标题关键词", r"标题|关键词|词库|词表|title|keyword"),
        ("batch", "批量发品", r"批量|自动发|自动化|一键|batch|bulk|automat|pipeline|\d+ ?(款|个|条).{0,12}(发品|上架|发布|草稿|上新)|(发品|上架|发布|上新|草稿).{0,12}\d+ ?(款|个|条)|\d+\+? (products?|listings?|skus?|drafts?)"),
        ("tune", "商品诊断优化", r"优化|诊断|核查|体检|整改|质量分|提升|optimi[sz]|audit|diagnos|improv|boost|quality score"),
        ("detail", "详情与文案", r"详情|文案|卖点|描述|规格|参数|属性|目录|多语|翻译|双语|detail|copy|description|selling point|spec|attribute|catalog|bilingual|translat|a\+"),
        ("new", "上新发品", r"发品|上架|上新|发布|草稿|商品|listing|listed|publish|launch|draft|product page"),
    ],
    "visual": [
        ("video", "视频与封面", r"视频|短片|分镜|动画|封面|video|storyboard|animation|thumbnail|\breel|tvc"),
        ("fix", "修图与批量处理", r"水印|抠图|白底|精修|(?<!装)修图|换背景|去背景|背景替换|替换|去除|裁剪|改尺寸|统一尺寸|批量.{0,8}(统一|处理|修|改)|清理|高清化|放大|修复|watermark|cutout|retouch|background (remov|replac|swap)|remov|replace|resiz|cleanup|clean.?up|upscal|standardi[sz]|restor|white background|photo editing"),
        ("brand", "品牌与 Logo", r"logo|标志|品牌视觉|品牌形象|品牌手册|视觉识别|名片|头像|吉祥物|ip 形象|\bvi\b|brand (identity|visual|kit|book|manual|guideline)|business card|avatar|mascot"),
        ("pack", "包装与标签", r"包装|礼盒设计|彩盒|标签|吊牌|贴纸|说明书|刀模|packaging|package design|label|hang ?tag|sticker|user manual|instruction|dieline|mockup"),
        ("draw", "产品设计与图稿", r"图纸|工艺单|设计稿|款式|花型|图案|印花|线稿|渲染|效果图|三视图|爆炸图|装配|建模|3d|平面图|户型|产品开发|系列开发|系列设计|插画|图标|刺绣|招牌|tech pack|drawing|render|sketch|pattern|floor plan|concept|collection|prototype|\bcad\b|product design|line designed|illustrat|\bicons?\b|embroider|signage"),
        ("deck", "画册与 PPT", r"画册|图册|目录|宣传册|手册|折页|ppt|幻灯|演示|简报|白皮书|brochure|catalog|flyer|leaflet|\bdeck|slides?\b|presentation|lookbook|booklet"),
        ("shop", "店铺装修", r"店铺(装修|首页|视觉|设计|页|改版|横幅|形象)|旺铺|店招|横幅|首页|装修|橱窗|轮播|banner|storefront|store (design|visual|page|decor|homepage|redesign)|homepage|carousel|minisite"),
        ("page", "详情页", r"详情|长图|产品页|商品页|a\+|detail|pdp|infographic|product pages?|listing page"),
        ("scene", "场景与模特图", r"场景|模特|上身|试穿|穿搭|生活|氛围|摄影|lifestyle|scene|\bmodels?\b|on.?model|photoshoot|try.?on|in.?use|outfit"),
        ("ad", "海报与广告图", r"海报|广告|营销|促销|推广|活动|节日|社媒|朋友圈|展会|展位|易拉宝|邀请函|贺卡|旗帜|poster|\bads?\b|advert|marketing|promo|campaign|social|creative|invitation|flag|booth|collateral"),
        ("main", "主图与产品图", r"主图|产品图|商品图|套图|电商图|组图|图片|出图|素材|\d+ ?张|images?|photos?|pictures?|visuals?|hero|gallery|shots?|assets?"),
    ],
    "inquiry": [
        ("check", "买家背调", r"背调|背景调查|尽调|核验|核实|验证|画像|风险|中间商|骗|真伪|资信|due diligence|background|\bvet|verif|profil|risk|scam|fraud|credit|intel"),
        ("quote", "报价与单证", r"报价|形式发票|\bpi\b|发票|单证|装箱单|合同|rfq|询价|规格书|工程量|quot|invoice|packing list|contract|datasheet|\bboq"),
        ("crm", "客户管理与跟进", r"crm|客户表|客户管理|客户档案|跟进|沉睡|沉默|激活|唤醒|唤回|回访|复购|老客户|流失|分层|去重|follow.?up|dormant|silent|reactivat|re.?engag|retention|churn|segment|customer (list|database|management)"),
        ("deal", "谈判与成交", r"谈判|议价|压价|砍价|还价|成交|拿下|签下|订单|成单|逼单|催单|转化|negotiat|clos(e|ed|ing)\b|\bdeals?\b|\borders?\b|\bwon\b|\bwins?\b|convert|conversion"),
        ("team", "销售复盘与培训", r"复盘|sop|话术|培训|团队|考核|绩效|提成|规律|手册|知识库|review|script|training|team|coaching|playbook|kpi|knowledge base"),
        ("reply", "询盘回复与分级", r"询盘|回复|接待|分级|分类|优先级|自动回|消息|聊天|沟通|翻译|邮件|线索|inquir|enquir|repl(y|ies)|respon|triage|prioriti|message|chat|email|communicat|whatsapp|\bleads?\b"),
    ],
    "ops": [
        ("ads", "广告投放", r"广告|直通车|投放|推广|出价|竞价|点击成本|p4p|roas|acos|\bads?\b|advert|campaign|ppc|\bcpc|bidding|\bbid"),
        ("report", "日报周报与看板", r"日报|周报|月报|报表|看板|汇总|监控|播报|快照|仪表|daily|weekly|monthly|dashboard|report|monitor|snapshot|tracker|digest"),
        ("audit", "店铺诊断", r"诊断|体检|审计|核查|盘点|diagnos|audit|health check"),
        ("data", "数据分析", r"数据|分析|归因|漏斗|rfm|根因|下滑|流量|销量|gmv|\bdata|analy|funnel|traffic|root cause|decline"),
        ("setup", "开店与店铺搭建", r"开店|入驻|搭建|新店|起店|从零|冷启动|setup|set up|launch|onboard|from scratch|from zero|new store"),
        ("grow", "店铺运营优化", r"优化|运营|增长|提升|改造|整改|改版|扭转|扭亏|恢复|策略|方案|活动|促销|optimi[sz]|operat|growth|revamp|overhaul|turnaround|recover|makeover|strategy|\bplan|promo"),
    ],
    "growth": [
        ("social", "社媒运营", r"社媒|社交|tiktok|抖音|小红书|领英|linkedin|facebook|instagram|youtube|pinterest|twitter|reddit|红人|达人|网红|起号|帖|短视频|social|influencer|creator|\bkol|\bposts?\b|viral"),
        ("mail", "开发信", r"开发信|邮件|群发|冷邮件|gmail|outreach|email|e-mail|\bcold|newsletter|\bedm"),
        ("seo", "SEO 与内容", r"seo|\bgeo\b|博客|文章|收录|外链|关键词|词库|可见度|新闻稿|资讯|blog|article|backlink|keyword|search visib|ai search|indexing|semrush|content (engine|strategy|system|calendar|plan)"),
        ("site", "独立站建站", r"独立站|建站|外贸站|网站|官网|站点|落地页|单页|首页|shopify|wordpress|woocommerce|商城|部署|\bsites?\b|website|landing|storefront|\b(store|shop) (built|launch|build)|deploy|theme|\bweb\b|portal|dtc"),
        ("lead", "找客户线索", r"线索|找客户|找买家|买家|客户开发|开发客户|客户池|采购商|进口商|经销商|分销|海关|名单|联系人|拓客|获客|首单|\bleads?\b|prospect|buyer|importer|distribut|customs|customer|wholesaler|client"),
        ("plan", "出海与品牌策略", r"展会|展位|广交会|参展|trade ?show|canton fair|booth|策略|战略|品牌|出海|拓展|市场|方案|广告|营销|strategy|brand|expansion|market|\bplan|\bads?\b"),
    ],
    "supply": [
        ("price", "比价与议价", r"比价|议价|谈判|砍价|核价|报价|询价|到岸|成本|利润|毛利|价格|price|pricing|negotiat|quot|rfq|inquiry|costing|\bcost|landed|profit|margin"),
        ("vendor", "供应商筛选", r"供应商|工厂|找厂|厂家|验厂|核验|核实|源头|代工|oem|odm|supplier|factor(y|ies)|vendor|verif|audit"),
        ("list", "找货到上架", r"代发|一件代发|无货源|上架|发品|草稿|铺货|上线|上市|dropship|listing|listed|draft|launch"),
        ("plan", "采购方案", r"采购|清单|方案|计划|预算|bom\b|procure|purchas|\bplan|budget"),
        ("find", "找货选款", r"找货|货源|找款|选款|同款|找|寻源|1688|sourc|find|found|search"),
    ],
}
REST = ("mix", "综合")

SCENES = {st: [(i, n) for i, n, _ in rs] + [REST] for st, rs in RULES.items()}
NAMES = {st: dict(v) for st, v in SCENES.items()}
_RE = {st: [(i, re.compile(r)) for i, _, r in rs] for st, rs in RULES.items()}


def scene(stage, *texts, fixed=None):
    """返回细分场景的 id；这个环节不细分（比如“其他”）返回空。"""
    if stage not in RULES:
        return ""
    if fixed in NAMES[stage]:
        return fixed
    text = " ".join(t for t in texts if t).lower().replace("-", " ")
    return next((i for i, r in _RE[stage] if r.search(text)), REST[0])
