"""第二批设计示例（丁、戊、己、庚）共用的零件：读内容、取图、图标、表格、写文件。内容都取自 content/，不影响正式站。"""
import html, json, re
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent          # 设计示例/
CON = OUT.parent / "content"
SITE = json.loads((CON / "site.json").read_text("utf-8"))
STAGES = SITE["stages"]
SHORT = {s["id"]: s["short"] for s in STAGES}
ALL = json.loads((CON / "official/all.json").read_text("utf-8"))
GUIDES = {p.stem: json.loads(p.read_text("utf-8")) for p in (CON / "guides").glob("*.json")}

N_ALL = f"{len(ALL):,}"                                 # 案例总数
N_ZH = len(list((CON / "cases").glob("*.json")))        # 有中文全文的
N_IMG = f"{sum(1 for x in ALL if x['img']):,}"          # 有成品图的
ST_N = Counter(x["st"] for x in ALL)                    # 每个环节多少个
IND_N = [(k, v) for k, v in Counter(x["ind"] for x in ALL).most_common() if k != "其他"]

e = lambda s: html.escape(str(s), quote=True)


def case(slug):
    return json.loads((CON / f"cases/{slug}.json").read_text("utf-8"))


C = {k: case(v) for k, v in {
    "FRIDGE": "45l-off-road-fridge-full-alibaba-image-video-design-suite",
    "STONE": "b2b-stone-product-image-sets-for-alibaba-store-listings",
    "RING": "alibaba-b2b-jewelry-listing-6-ai-generated-main-images",
    "RIBBON": "alibaba-storefront-8-premium-ribbon-images-in-32-rounds",
    "PET": "n4p-pet-brand-full-image-suite-for-amazon-alibaba",
    "PATCH": "b2b-embroidery-patch-product-lines-for-alibabacom",
    "CURTAIN": "curtain-51-hd-listing-images-for-alibaba-store",
    "FAUCET": "b2b-faucet-product-images-for-alibaba-international",
    "WEB": "alibaba-store-to-independent-b2b-site-full-strategy-design",
    "AUTO": "soho-auto-parts-store-built-on-alibaba-with-1688-sourcing",
    "INQ": "alibaba-leads-sorted-181-inquiries-classified-auto-replied",
    "ADS": "alibaba-ad-spend-optimized-cpc-cut-62-via-tiered-product-strategy",
    "HAT": "custom-hats-na-market-sourcing-listing-launch-playbook",
    "WIG": "ai-powered-wig-listing-multiplication-for-alibaba-b2b",
    "SOFA": "alibaba-detail-page-30-images-html-for-cushion-cover",
    "TOILET": "alibaba-smart-toilet-launch-images-emails-video",
    "LAMP": "luxury-b2b-lighting-site-built-with-ai-product-visuals",
    "DESK": "6-executive-desks-global-market-analysis-icbu-visual-assets",
    "GIFT": "alibaba-b2b-gift-product-launch-research-to-listing",
    "DIAG": "alibaba-store-diagnosis-5-track-competitor-analysis",
    "MKT": "refrigerated-truck-unit-global-market-research-competitor-analysis",
    "P556": "556-alibaba-product-titles-optimized-with-hot-keywords",
    "I887": "alibaba-store-5-sub-account-inquiry-audit-sales-playbook",
    "R702": "702-verified-gold-silver-camping-rfqs-sourced-from-alibaba",
    "DAILY": "alibaba-store-daily-report-ad-optimization-workflow",
    "ADS2": "alibaba-ads-optimization-cut-costs-40-via-data-driven-pruning",
    "WA": "49-leads-contacted-via-whatsapp-53-reply-rate",
    "HS": "56-verified-hs-84658467-buyers-via-customs-data",
    "SUP22": "22-suppliers-screened-top-picks-for-alibaba-store",
    "AMZ": "amazon-to-alibaba-supplier-sourcing-profit-analysis",
}.items()}
FRIDGE = C["FRIDGE"]

# 每个案例一句“大数字 + 说的是什么”，都出自案例自己的指标
BIG = {
    "FRIDGE": ("12 张", "车载冰箱主图"), "STONE": ("60+ 张", "石材产品图"), "RING": ("5 款", "首饰主图"),
    "RIBBON": ("8 张", "丝带店铺首页图"), "PET": ("30+ 件", "宠物品牌素材"), "PATCH": ("15+ 款", "刺绣布贴设计"),
    "CURTAIN": ("5+1 张", "窗帘整套商品图"), "FAUCET": ("6 张", "商用龙头主图"), "WEB": ("7 页", "独立站设计稿"),
    "AUTO": ("60+ 款", "豪车配件上架"), "INQ": ("181 条", "询盘分好级"), "ADS": ("−62%", "点击单价"),
    "HAT": ("5 张", "定制帽上架图"), "WIG": ("20 条", "假发商品"), "SOFA": ("30 张", "抱枕套详情图"),
    "TOILET": ("8 张", "智能马桶主图"), "LAMP": ("10+ 张", "灯具场景图"), "DESK": ("30+ 张", "大班台素材"),
    "GIFT": ("16 张", "环保袋产品图"), "DIAG": ("400+ 份", "店铺诊断报告"), "MKT": ("8 个来源", "交叉核对市场数据"),
    "P556": ("556 个", "产品重写标题"), "I887": ("887 条", "询盘逐条复盘"), "R702": ("702 条", "露营 RFQ 写好开场"),
    "DAILY": ("−36.7%", "单个商机成本"), "ADS2": ("¥1,133", "无效花费被揪出"), "WA": ("53%", "WhatsApp 回复率"),
    "HS": ("56 家", "真买家经提单核实"), "SUP22": ("22 家", "供应商背调打分"), "AMZ": ("3 个品类", "算清到岸利润"),
}
# 没有成品图的案例，封面上再放两三行数据
ROWS = {
    "INQ": [("15%", "是 A/B 类优质询盘"), ("20 套", "回复话术"), ("10+ 位", "买家做了背调")],
    "ADS": [("¥5.45", "新计划点击单价"), ("+210%", "曝光"), ("278→36", "推广产品")],
}

FACE = {"温杰": "i1/O1CN01sOHECMNZ85H1uxcY_!!6000000003712-2-tps-945-945.png", "李马辉": "i2/O1CN01uncbvGny3zB1uxcY_!!6000000002041-2-tps-945-945.png",
        "王景田": "i4/O1CN013bfeYbLCN5C1uxcY_!!6000000000664-2-tps-945-945.png", "徐琛": "i3/O1CN01xI70gd7wwJG1uxcY_!!6000000001072-2-tps-945-945.png"}
PEOPLE = [s for n in ("王景田", "徐琛", "温杰", "李马辉") for s in SITE["stories"] if s["name"] == n]
SHOTS = {0: [0], 1: [1], 3: [2], 5: [3]}  # 冰箱案例：只放原文标明是这一步生成的图


def src(c, i=0, n=720):
    return f'{c["images"][i]["src"]}_{n}x{n}q80.jpg_.webp'


def pic(c, i=0, n=720, cls="", alt=None):
    k = f' class="{cls}"' if cls else ""
    return f'<img{k} src="{e(src(c, i, n))}" alt="{e(alt or c["title"])}" referrerpolicy="no-referrer">'


def face(name, n=400):
    return f'<img src="https://s.alicdn.com/@img/imgextra/{FACE[name]}_{n}x{n}q80.jpg_.webp" alt="{name}" referrerpolicy="no-referrer">'


def tbl(t):
    if not t:
        return ""
    return ('<div class="tbl"><table><tr>' + "".join(f"<th>{e(h)}</th>" for h in t["head"]) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["rows"]) + "</table></div>")


def mark(t):
    return re.sub(r"【([^】]*)】", r"<mark>\1</mark>", e(t))


def meta(c):
    return f'{SHORT[c["stage"]]} · {e(c["industry"])}'


def ic(d, s=20, w=1.8):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'


D = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-4.5 4 3.5 3-2.5 4 3.5"/>',
    "chat": '<path d="M20 11.5a8 8 0 0 1-11.7 7.1L4 20l1.3-4.1A8 8 0 1 1 20 11.5Z"/>',
    "chart": '<path d="M5 20v-9M12 20V4M19 20v-6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/>',
    "box": '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m4 7.5 8 4.5 8-4.5M12 12v9"/>',
    "go": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "ok": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "no": '<path d="M7 7l10 10M17 7 7 17"/>',
    "book": '<path d="M5 4h10a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3V4Z"/><path d="M5 17a3 3 0 0 1 3-3h10"/>',
    "grid": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    "flag": '<path d="M6 21V4M6 5h11l-2 4 2 4H6"/>',
    "down": '<path d="m6 9 6 6 6-6"/>',
}
I = lambda k, s=20, w=1.8: ic(D[k], s, w)
STAGE_IC = {s["id"]: s["icon"] for s in STAGES}

LOGO = '<a class="brand" href="{0}"><img src="{1}" alt="Accio" width="77" height="22"><b>Work</b></a>'
BASE = """
*,::before,::after{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%}
body{margin:0;overflow-x:clip;-webkit-font-smoothing:antialiased;font:16px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif}
:root{--num:"DIN Alternate","Bahnschrift","Helvetica Neue","Arial Narrow",Arial,sans-serif}
h1,h2,h3,h4,p,ul,ol,dl,dd,figure,blockquote{margin:0;padding:0}ul,ol{list-style:none}a{color:inherit;text-decoration:none}img{display:block;max-width:100%}
button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer}input{font:inherit;color:inherit;border:0;background:none;outline:0}
i{font-style:normal}mark{background:none;color:inherit}h1,h2{text-wrap:balance}
.brand{display:flex;align-items:center;gap:5px;font-size:20px;font-weight:800;letter-spacing:-.02em;flex:none}
.tbl{overflow-x:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;vertical-align:top}th,td:not(:last-child){white-space:nowrap}
:focus-visible{outline:3px solid #06bfa1;outline-offset:2px}
@media(prefers-reduced-motion:reduce){*,::before,::after{animation:none!important;transition:none!important}}
"""
COPY = ("<script>document.addEventListener('click',function(ev){var b=ev.target.closest('[data-copy]');if(!b)return;"
        "var t=b.querySelector('span')||b,o=t.dataset.o||(t.dataset.o=t.textContent),s=b.dataset.copy;"
        "function done(ok){t.textContent=ok?'已复制':'没复制上';setTimeout(function(){t.textContent=o},1500)}"
        "function old(){var a=document.createElement('textarea');a.value=s;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();"
        "var ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();done(ok)}"
        "if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(s).then(function(){done(true)},old)}else old()})</script>")


def out(name, title, css, body, js=""):
    (OUT / name).write_text(
        f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title><link rel="icon" href="favicon.svg"><style>{BASE}{css}</style></head><body>{body}{COPY}'
        f'{f"<script>{js}</script>" if js else ""}</body></html>', "utf-8")
