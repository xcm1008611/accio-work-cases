#!/usr/bin/env python3
"""三套设计示例：甲（官网同款）、乙（作品墙）、丙（商业杂志）。每套一个首页、一个案例详情页。内容取自 content/，不影响正式站。"""
import html, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CON = HERE.parent / "content"
SITE = json.loads((CON / "site.json").read_text("utf-8"))
SHORT = {s["id"]: s["short"] for s in SITE["stages"]}
e = lambda s: html.escape(str(s), quote=True)
case = lambda s: json.loads((CON / f"cases/{s}.json").read_text("utf-8"))

FRIDGE = case("45l-off-road-fridge-full-alibaba-image-video-design-suite")
STONE = case("b2b-stone-product-image-sets-for-alibaba-store-listings")
RING = case("alibaba-b2b-jewelry-listing-6-ai-generated-main-images")
RIBBON = case("alibaba-storefront-8-premium-ribbon-images-in-32-rounds")
PET = case("n4p-pet-brand-full-image-suite-for-amazon-alibaba")
PATCH = case("b2b-embroidery-patch-product-lines-for-alibabacom")
CURTAIN = case("curtain-51-hd-listing-images-for-alibaba-store")
BRUSH = case("alibaba-product-listing-6-optimized-main-images-for-hair-brush")
FAUCET = case("b2b-faucet-product-images-for-alibaba-international")
WEB = case("alibaba-store-to-independent-b2b-site-full-strategy-design")
AUTO = case("soho-auto-parts-store-built-on-alibaba-with-1688-sourcing")
INQ = case("alibaba-leads-sorted-181-inquiries-classified-auto-replied")
ADS = case("alibaba-ad-spend-optimized-cpc-cut-62-via-tiered-product-strategy")
HAT = case("custom-hats-na-market-sourcing-listing-launch-playbook")
WIG = case("ai-powered-wig-listing-multiplication-for-alibaba-b2b")
RAIN = case("b2b-rainwear-product-image-suite-for-alibaba-storefront")
SOFA = case("alibaba-detail-page-30-images-html-for-cushion-cover")
TOILET = case("alibaba-smart-toilet-launch-images-emails-video")
LAMP = case("luxury-b2b-lighting-site-built-with-ai-product-visuals")
DESK = case("6-executive-desks-global-market-analysis-icbu-visual-assets")
GIFT = case("alibaba-b2b-gift-product-launch-research-to-listing")
DIAG = case("alibaba-store-diagnosis-5-track-competitor-analysis")
MKT = case("refrigerated-truck-unit-global-market-research-competitor-analysis")

FACE = {"温杰": "i1/O1CN01sOHECMNZ85H1uxcY_!!6000000003712-2-tps-945-945.png", "李马辉": "i2/O1CN01uncbvGny3zB1uxcY_!!6000000002041-2-tps-945-945.png",
        "王景田": "i4/O1CN013bfeYbLCN5C1uxcY_!!6000000000664-2-tps-945-945.png", "徐琛": "i3/O1CN01xI70gd7wwJG1uxcY_!!6000000001072-2-tps-945-945.png"}
PEOPLE = [s for n in ("王景田", "徐琛", "温杰", "李马辉") for s in SITE["stories"] if s["name"] == n]


def pic(c, i, n=720, cls=""):
    return f'<img{f" class={cls}" if cls else ""} src="{e(c["images"][i]["src"])}_{n}x{n}q80.jpg_.webp" alt="{e(c["title"])}" referrerpolicy="no-referrer">'


def face(name):
    return f'<img src="https://s.alicdn.com/@img/imgextra/{FACE[name]}_400x400q80.jpg_.webp" alt="{name}" referrerpolicy="no-referrer">'


def tbl(t):
    if not t:
        return ""
    return ('<div class="tbl"><table><tr>' + "".join(f"<th>{e(h)}</th>" for h in t["head"]) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["rows"]) + "</table></div>")


def mark(t):
    return re.sub(r"【([^】]*)】", r"<mark>\1</mark>", e(t))


ic = lambda d: f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
FIND, UP, GO = ic('<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>'), ic('<path d="M12 19V5M6 11l6-6 6 6"/>'), ic('<path d="M5 12h14M13 6l6 6-6 6"/>')
LOGO = '<a class="brand" href="{0}"><img src="logo.svg" alt="Accio" width="77" height="22"><b>Work</b></a>'
BASE = """
*,::before,::after{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%}
body{margin:0;overflow-x:clip;-webkit-font-smoothing:antialiased;font:16px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif}
h1,h2,h3,h4,p,ul,ol,figure,blockquote{margin:0;padding:0}ul,ol{list-style:none}a{color:inherit;text-decoration:none}img{display:block;max-width:100%}
button{font:inherit;color:inherit;border:0;background:none;cursor:pointer}input{font:inherit;color:inherit;border:0;background:none;outline:0}
mark{background:none;color:inherit}.brand{display:flex;align-items:center;gap:5px;font-size:20px;font-weight:800;letter-spacing:-.02em}
.tbl{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:15px}th,td{text-align:left;vertical-align:top}
:focus-visible{outline:3px solid #06bfa1;outline-offset:2px}
"""
COPY = """<script>document.addEventListener('click',function(ev){var b=ev.target.closest('[data-copy]');if(!b)return;var o=b.textContent;navigator.clipboard.writeText(b.dataset.copy).then(function(){b.textContent='已复制';setTimeout(function(){b.textContent=o},1500)})})</script>"""


def out(name, title, css, body):
    (HERE / name).write_text(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                             f'<title>{title}</title><link rel="icon" href="favicon.svg"><style>{BASE}{css}</style></head><body>{body}{COPY}</body></html>', "utf-8")


# =============== 甲：官网同款 ===============
CSS_A = """
:root{--ink:#0b1416;--sub:#5b6b6c;--g:#12a56b;--line:#e4edea}
body{color:var(--ink);background:#f6faf8}
.w{max-width:1200px;margin:auto;padding-inline:max(20px,4vw)}
.sky{background:radial-gradient(620px 420px at 16% 60px,#b3f6f4 0,transparent 72%),radial-gradient(620px 420px at 42% 20px,#bdf5dc 0,transparent 72%),radial-gradient(700px 420px at 90% 0,#d7f9e6 0,transparent 70%)}
.nav{display:flex;align-items:center;gap:30px;height:72px;font-size:15px}.nav .brand{margin-right:10px}.nav>a:not([class]){color:#33474a}.nav .dl{margin-left:auto}
.btn{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 22px;border-radius:99px;background:var(--ink);color:#fff;font-weight:600;font-size:15px;white-space:nowrap}.btn.lite{background:#fff;color:var(--ink);box-shadow:0 0 0 1px #d5e2de}
.hero{text-align:center;padding-top:clamp(36px,6vw,72px)}
h1{font-size:clamp(34px,5.4vw,66px);line-height:1.16;font-weight:900;letter-spacing:-.035em;text-wrap:balance}
.ask{display:flex;align-items:center;gap:12px;max-width:760px;margin:34px auto 0;padding:10px 10px 10px 26px;background:#fff;border-radius:22px;box-shadow:0 0 0 1px rgba(11,20,22,.05),0 24px 60px -20px rgba(8,90,75,.28)}
.ask input{flex:1;height:48px;font-size:17px}.ask button{width:48px;height:48px;border-radius:15px;background:linear-gradient(140deg,#24c48a,#0aa6b8);color:#fff;display:grid;place-items:center}
.tabs{display:flex;justify-content:center;flex-wrap:wrap;gap:8px;margin-top:22px}.tabs{scrollbar-width:none}.tabs a{padding:7px 18px;border-radius:99px;background:rgba(255,255,255,.72);font-size:15px;color:#33474a}.tabs .on{background:var(--ink);color:#fff;font-weight:600}
.app{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);margin-top:44px;background:#fff;border-radius:28px;text-align:left;overflow:hidden;box-shadow:0 0 0 1px rgba(11,20,22,.05),0 40px 90px -40px rgba(8,90,75,.38)}
.chat{display:flex;flex-direction:column;gap:18px;padding:32px}
.me{align-self:flex-end;max-width:92%;padding:14px 18px;border-radius:20px 20px 6px 20px;background:#e3f7ee;font-weight:500}
.ai{color:#2b3c3e}.ai b{display:block;margin-bottom:4px;color:var(--ink)}
.file{display:flex;align-items:center;gap:12px;padding:11px 14px;border-radius:14px;background:#f5f9f7;font-size:15px}.file i{width:34px;height:34px;border-radius:10px;background:linear-gradient(140deg,#8ee8d4,#69c8f4);flex:none}.file span{margin-left:auto;color:var(--sub);font-size:14px}
.chat .btn{margin-top:auto;align-self:flex-start}
.shots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr));gap:10px;padding:14px;background:#eef6f3}.shots img{width:100%;height:100%;aspect-ratio:1;object-fit:cover;border-radius:16px}.shots img:first-child{grid-area:1/1/3/3}
.sec{padding-top:clamp(64px,8vw,112px)}h2{font-size:clamp(26px,3.2vw,42px);line-height:1.25;font-weight:850;letter-spacing:-.025em}.sec>h2,.sec .mid{text-align:center}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px;margin-top:40px}
.card{background:#fff;border-radius:24px;overflow:hidden;box-shadow:0 0 0 1px rgba(11,20,22,.05),0 18px 40px -28px rgba(8,90,75,.4);transition:transform .25s,box-shadow .25s}.card:hover{transform:translateY(-5px);box-shadow:0 0 0 1px rgba(11,20,22,.05),0 30px 50px -26px rgba(8,90,75,.5)}
.cover{position:relative;aspect-ratio:16/10;overflow:hidden;background:linear-gradient(150deg,#d9fbf0,#a9ecd8)}.cover.blue{background:linear-gradient(150deg,#e3f1ff,#a9d2ff)}.cover.sky2{background:linear-gradient(150deg,#defaff,#9fe3ee)}
.cover p{position:absolute;left:24px;top:22px;font-size:16px;font-weight:600;line-height:1.4;color:#1c4a44}.cover p b{display:block;font-size:46px;line-height:1.05;font-weight:900;letter-spacing:-.04em;color:var(--ink)}
.cover img{position:absolute;right:-12px;bottom:-34px;width:54%;aspect-ratio:1;object-fit:cover;border-radius:20px;border:5px solid #fff;transform:rotate(-6deg);box-shadow:0 18px 34px -14px rgba(6,60,50,.45)}
.sheet{position:absolute;right:-14px;bottom:-16px;width:60%;padding:14px 26px 24px 16px;border-radius:16px;background:#fff;transform:rotate(-4deg);font-size:13px;line-height:1.5;box-shadow:0 18px 34px -14px rgba(6,60,50,.4)}.sheet li{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid #edf2f0}.sheet li:last-child{border:0}.sheet b{white-space:nowrap}
.card div+div,.txt{padding:20px 24px 24px}.card h3{font-size:18px;line-height:1.5;font-weight:700}.card small{display:block;margin-top:8px;font-size:14px;color:var(--sub)}
.ppl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;margin-top:40px}.pp{display:flex;flex-direction:column;border-radius:24px;overflow:hidden;background:linear-gradient(180deg,#fff 20%,#d3f6e2);box-shadow:0 0 0 1px rgba(11,20,22,.05)}.pp:nth-child(even){background:linear-gradient(180deg,#fff 20%,#d6e9ff)}
.pp p{padding:26px 22px 24px;font-size:15px}.pp footer{display:flex;align-items:center;gap:14px;margin-top:auto;padding:14px 18px;background:#36b37e;color:#fff;line-height:1.35;font-size:14px}.pp:nth-child(even) footer{background:#3b82e6}.pp img{width:60px;height:60px;border-radius:16px;object-fit:cover}.pp b{display:block;font-size:17px}
.end{margin-block:clamp(64px,8vw,112px) 56px;padding:clamp(40px,6vw,72px) 24px;border-radius:32px;text-align:center;background:radial-gradient(500px 300px at 20% 0,#aef3ee,transparent 70%),radial-gradient(600px 320px at 85% 100%,#a9d8ff,transparent 70%),#c8f7e2}.end p{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin-top:26px}
/* 详情 */
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:56px;align-items:center;padding-block:44px 64px}.top h1{font-size:clamp(32px,4vw,50px)}.crumb{color:#33595a;font-size:15px;margin-bottom:16px}.lead{margin-top:18px;font-size:18px;color:#3b4c4e}.acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.stack{position:relative;aspect-ratio:1.12}.stack img{position:absolute;border-radius:28px;border:6px solid #fff;object-fit:cover;box-shadow:0 34px 60px -28px rgba(6,60,50,.55)}.stack img:nth-child(1){left:0;top:0;width:74%;aspect-ratio:1}.stack img:nth-child(2){right:0;top:8%;width:38%;aspect-ratio:1;transform:rotate(5deg)}.stack img:nth-child(3){right:5%;bottom:0;width:46%;aspect-ratio:1;transform:rotate(-4deg)}
.nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));background:#fff;border-radius:24px;padding:26px 10px;box-shadow:0 0 0 1px rgba(11,20,22,.05)}.nums div{text-align:center;color:var(--sub);font-size:15px}.nums b{display:block;font-size:40px;line-height:1.15;font-weight:900;letter-spacing:-.03em;color:var(--ink)}
.body{max-width:880px;margin:auto}.turn{display:flex;flex-direction:column;gap:18px;margin-top:20px;padding:30px;background:#fff;border-radius:24px;box-shadow:0 0 0 1px rgba(11,20,22,.05)}.turn .me{max-width:82%}.turn .im{display:grid}.turn .im img{border-radius:18px;width:100%;aspect-ratio:3/2;object-fit:cover}
th{padding:10px 14px;background:#f1f7f5;font-weight:600}th:first-child{border-radius:10px 0 0 10px}th:last-child{border-radius:0 10px 10px 0}td{padding:11px 14px;border-bottom:1px solid #edf2f0}
.pr{display:flex;gap:20px;align-items:center;margin-top:14px;padding:20px 22px;background:#fff;border-radius:20px;box-shadow:0 0 0 1px rgba(11,20,22,.05)}.pr p{flex:1}.pr mark{padding:2px 8px;border-radius:8px;background:#dcf7ea;color:#0a6e4c;font-weight:600}
@media(max-width:900px){.app,.top{grid-template-columns:minmax(0,1fr)}.shots{order:-1}.cards,.ppl{grid-template-columns:repeat(2,minmax(0,1fr))}.nav>a:not([class]){display:none}}
@media(max-width:600px){.cards,.ppl{grid-template-columns:minmax(0,1fr)}.chat,.turn{padding:20px}.nums{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 0}.pr{flex-direction:column;align-items:flex-start}.tabs{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;margin-inline:-20px;padding-inline:20px}.tabs a{flex:none}.ask{padding-left:18px}}
"""
NAV_A = f'<nav class="nav w">{LOGO.format("a-home.html")}<a href="#">实践指南</a><a href="#">用户案例</a><a href="#">新手入门</a><a class="btn dl" href="#">免费下载</a></nav>'


def cover_a(c, big, small, tone="", i=0, rows=None):
    art = ('<ul class="sheet">' + "".join(f"<li>{e(a)}<b>{e(b)}</b></li>" for a, b in rows) + "</ul>") if rows else pic(c, i, 480)
    return (f'<a class="card" href="a-case.html"><div class="cover {tone}"><p><b>{e(big)}</b>{e(small)}</p>{art}</div>'
            f'<div><h3>{e(c["title"])}</h3><small>{SHORT[c["stage"]]} · {e(c["industry"])}</small></div></a>')


s2 = FRIDGE["steps"][1]
out("a-home.html", "示例甲 首页", CSS_A, f"""
<div class="sky">{NAV_A}<main class="w"><section class="hero"><h1>看同行怎么用 Accio Work<br>把生意做成</h1>
<form class="ask" onsubmit="return false"><input placeholder="你想做什么？比如：给产品做一套主图" aria-label="搜案例"><button aria-label="搜索">{UP}</button></form>
<p class="tabs">{''.join(f'<a href="#"{" class=on" if s["id"]=="visual" else ""}>{s["short"]}</a>' for s in SITE["stages"])}</p>
<div class="app"><div class="chat"><p class="me">{e(FRIDGE["steps"][0]["prompt"])}</p><p class="ai"><b>Accio Work</b>{e(FRIDGE["steps"][0]["result"])}</p>
<p class="file"><i></i>接着做了国际站图<span>12 张</span></p><p class="file"><i></i>又做了宣传视频<span>3 条</span></p><a class="btn" href="a-case.html">看完整过程 {GO}</a></div>
<div class="shots">{pic(FRIDGE,0)}{pic(FRIDGE,1,480)}{pic(FRIDGE,5,480)}</div></div></section>
<section class="sec"><h2>今天值得看的案例</h2><div class="cards">
{cover_a(STONE,"60+ 张","石材产品图","",5)}{cover_a(INQ,"181 条","询盘分好级","blue",rows=[("A/B 类优质询盘","约 15%"),("C/D 类询盘","约 85%"),("写好的回复话术","20 套"),("做了背调的买家","10+ 位")])}{cover_a(PATCH,"15 款","布贴不打样先出图","sky2",4)}
{cover_a(ADS,"−62%","点击单价","sky2",rows=[("新计划点击单价","¥5.45"),("曝光","+210%"),("点击","+158%"),("推广产品","278→36")])}{cover_a(AUTO,"60+ 款","豪车配件上架","",1)}{cover_a(WEB,"7 页","独立站设计稿","blue",0)}
</div></section>
<section class="sec"><h2>用它赚到钱的真实生意人</h2><div class="ppl">{''.join(f'<a class="pp" href="#"><p>{e(p["text"])}</p><footer>{face(p["name"])}<span><b>{p["name"]}</b>{e(p["role"])}</span></footer></a>' for p in PEOPLE)}</div></section>
<section class="end"><h2>第一次用？半小时跑通第一个任务</h2><p><a class="btn" href="#">免费下载</a><a class="btn lite" href="#">看新手入门</a></p></section></main></div>""")


def turns_a(c, shots):
    r = ""
    for i, s in enumerate(c["steps"]):
        im = "".join(pic(c, k, 960) for k in shots.get(i, []))
        r += f'<li class="turn"><p class="me">{e(s["prompt"])}</p><p class="ai"><b>Accio Work</b>{e(s["result"])}</p>{f"<div class=im>{im}</div>" if im else ""}{tbl(s["table"]) if not im else ""}</li>'
    return r


SHOTS = {0: [0], 1: [1], 3: [2], 5: [3]}  # 只放原文标明是这一步生成的图
NUMS = "".join(f'<div><b>{e(m["value"])}</b>{e(m["label"])}</div>' for m in FRIDGE["metrics"])
out("a-case.html", "示例甲 案例详情", CSS_A, f"""
<div class="sky">{NAV_A}<main class="w"><header class="top"><div><p class="crumb">用户案例 / 图片视频</p><h1>{e(FRIDGE["title"])}</h1><p class="lead">{e(FRIDGE["summary"])}</p><p class="acts"><a class="btn" href="#">在 Accio Work 里照着做</a><a class="btn lite" href="#">英文原文</a></p></div>
<div class="stack">{pic(FRIDGE,0)}{pic(FRIDGE,1,480)}{pic(FRIDGE,5,480)}</div></header>
<div class="nums">{NUMS}</div>
<section class="sec body"><h2>他们是这么聊出来的</h2><ol>{turns_a(FRIDGE,SHOTS)}</ol></section>
<section class="sec body"><h2>换成你的产品试一遍</h2>{''.join(f'<div class="pr"><p>{mark(r["prompt"])}</p><button class="btn lite" data-copy="{e(r["prompt"])}">复制</button></div>' for r in FRIDGE["replay"])}</section>
<section class="sec"><h2>看看别的案例</h2><div class="cards">{cover_a(STONE,"60+ 张","石材产品图","",5)}{cover_a(PATCH,"15 款","布贴不打样先出图","sky2",4)}{cover_a(AUTO,"60+ 款","豪车配件上架","blue",1)}</div></section><div style="height:80px"></div></main></div>""")

# =============== 乙：作品墙 ===============
CSS_B = """
:root{--ink:#111;--sub:#6e6e73;--blue:#1f6bff}
body{color:var(--ink);background:#fff}.w{padding-inline:max(16px,2.2vw)}
.nav{display:flex;align-items:center;gap:28px;height:68px;font-size:15px}.nav>a:not([class]){color:var(--sub)}.nav label{display:flex;align-items:center;gap:10px;margin-left:auto;width:min(320px,34vw);height:42px;padding:0 16px;border-radius:12px;background:#f2f2f4;color:var(--sub)}.nav input{width:100%;font-size:15px}.nav .dl{font-weight:600}
.fil{display:flex;gap:26px;overflow-x:auto;padding-block:8px 18px;font-size:16px;color:var(--sub);scrollbar-width:none}.fil a{flex:none;padding-bottom:4px}.fil .on{color:var(--ink);font-weight:700;border-bottom:2px solid var(--ink)}
.wall{columns:5;column-gap:14px}.t{position:relative;display:block;break-inside:avoid;margin-bottom:14px;border-radius:18px;overflow:hidden;background:#f5f5f6}.t img{width:100%;transition:transform .5s}.t:hover img{transform:scale(1.04)}
.t.tall img{aspect-ratio:3/4;object-fit:cover}.t.wide img{aspect-ratio:4/3;object-fit:cover}
.t span{position:absolute;inset:auto 0 0;padding:56px 16px 14px;color:#fff;font-size:15px;line-height:1.45;font-weight:600;background:linear-gradient(transparent,rgba(0,0,0,.68))}
.hi{padding:8px 4px 30px;background:none;border-radius:0}.hi h1{font-size:clamp(32px,2.5vw,44px);line-height:1.14;font-weight:800;letter-spacing:-.04em}.hi p{margin-top:16px;color:var(--sub)}
.n{padding:22px 20px 20px;color:#fff;background:var(--blue)}.n b{display:block;font-size:clamp(44px,4.6vw,72px);line-height:1;font-weight:800;letter-spacing:-.05em}.n h3{margin-top:36px;font-size:17px;line-height:1.45;font-weight:600}.n.k{background:#111}.n.m{background:#14c38e;color:#04231a}.n.y{background:#ffd84d;color:#241c00}
.q{padding:20px;background:#f2f2f4}.q p{font-size:16px;line-height:1.65}.q footer{display:flex;align-items:center;gap:10px;margin-top:18px;font-size:14px;color:var(--sub);line-height:1.35}.q footer img{width:44px;height:44px;border-radius:50%}.q b{display:block;color:var(--ink)}
/* 详情 */
.two{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:clamp(28px,4vw,72px);align-items:start;padding-bottom:90px}.ims{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.ims img{width:100%;border-radius:18px;background:#f5f5f6}.ims img:first-child{grid-column:1/3;aspect-ratio:4/3;object-fit:cover}
.info{position:sticky;top:24px;max-height:calc(100vh - 48px);overflow-y:auto;scrollbar-width:none}.info>small{font-size:15px;color:var(--sub)}.info h1{margin-top:8px;font-size:clamp(28px,2.9vw,42px);line-height:1.2;font-weight:800;letter-spacing:-.03em}.info>p{margin-top:14px;color:#3a3a3d}
.nums{display:flex;flex-wrap:wrap;gap:12px 32px;margin-top:24px}.nums div{font-size:14px;color:var(--sub)}.nums b{display:block;font-size:34px;line-height:1.15;font-weight:800;letter-spacing:-.04em;color:var(--ink)}
.btn{display:inline-flex;justify-content:center;align-items:center;width:100%;height:52px;margin-top:24px;border-radius:14px;background:var(--ink);color:#fff;font-weight:600}
h2{margin:36px 0 6px;font-size:22px;letter-spacing:-.02em}details{border-top:1px solid #e6e6ea}summary{position:relative;padding:15px 34px 15px 0;font-weight:600;cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}summary::after{content:"+";position:absolute;right:4px;top:14px;font-size:22px;line-height:1.2;font-weight:400;color:var(--sub)}[open] summary::after{content:"−"}details>p{padding-bottom:14px;color:#3a3a3d}th,td{padding:8px 10px 8px 0;border-top:1px solid #ececf0;font-size:14px}.tbl{margin-bottom:18px}
.pr{margin-top:12px;padding:16px 18px;border-radius:14px;background:#f2f2f4;font-size:15px}.pr mark{color:var(--blue);font-weight:600}.pr button{display:block;margin-top:8px;padding:6px 0;font-weight:700}
.sec h2{font-size:28px;margin-bottom:20px}
@media(max-width:1300px){.wall{columns:4}}@media(max-width:960px){.wall{columns:3}.two{grid-template-columns:minmax(0,1fr)}.info{position:static;max-height:none}.nav>a:not([class]){display:none}}@media(max-width:640px){.wall{columns:2;column-gap:10px}.t{margin-bottom:10px;border-radius:14px}.hi{column-span:all;padding-bottom:18px}.t span{font-size:13px;padding:40px 10px 10px}.n,.q{padding:16px 14px}.n h3{margin-top:22px;font-size:15px}.q p{font-size:14px}.nav{gap:12px}.nav .dl{display:none}.nav label{width:auto;flex:1}}
"""
NAV_B = f'<nav class="nav w">{LOGO.format("b-home.html")}<a href="#">案例</a><a href="#">指南</a><a href="#">入门</a><label>{FIND}<input placeholder="搜案例" aria-label="搜案例"></label><a class="dl" href="#">免费下载</a></nav>'
t = lambda c, i, cls="": f'<a class="t {cls}" href="b-case.html">{pic(c, i)}<span>{e(c["title"])}</span></a>'
n = lambda c, v, cls="": f'<a class="t n {cls}" href="b-case.html"><b>{v}</b><h3>{e(c["title"])}</h3></a>'
q = lambda p: f'<a class="t q" href="#"><p>{e(p["text"])}</p><footer>{face(p["name"])}<span style="all:unset"><b>{p["name"]}</b>{e(p["role"])}</span></footer></a>'
tiles = [t(FRIDGE, 0, "tall"), n(INQ, "181"), t(HAT, 0), q(PEOPLE[1]), t(WIG, 0),
         t(STONE, 5, "wide"), t(RIBBON, 0, "tall"), n(ADS, "−62%", "k"), t(PATCH, 4), t(LAMP, 1, "wide"),
         t(AUTO, 1, "wide"), t(SOFA, 0, "tall"), t(BRUSH, 4, "wide"), n(DIAG, "400+", "y"), t(RING, 5),
         q(PEOPLE[0]), t(PET, 0), t(TOILET, 0), n(AUTO, "60+", "m"), t(RAIN, 0),
         t(FAUCET, 0), t(CURTAIN, 2, "wide"), t(GIFT, 0), t(DESK, 0, "wide")]
fil = "".join(f'<a href="#"{" class=on" if i == 0 else ""}>{x}</a>' for i, x in enumerate(["全部", *SHORT.values()]))
out("b-home.html", "示例乙 首页", CSS_B, f"""{NAV_B}<main class="w"><div class="fil">{fil}</div><div class="wall">
<div class="t hi"><h1>这些，都是<br>用 Accio Work<br>做出来的</h1><p>点开任何一张，看它怎么一步步做成。</p></div>{''.join(tiles)}</div></main>""")
more = "".join([t(STONE, 1), t(CURTAIN, 3), t(RIBBON, 1), t(PET, 3), t(AUTO, 0)])
out("b-case.html", "示例乙 案例详情", CSS_B, f"""{NAV_B}<main class="w"><div class="two" style="padding-top:12px"><div class="ims">{''.join(pic(FRIDGE,i) for i in (0,1,2,3,5))}{pic(FRIDGE,4)}</div>
<div class="info"><small>图片视频 · 汽配 · 17 轮对话</small><h1>{e(FRIDGE["title"])}</h1><p>{e(FRIDGE["summary"])}</p><div class="nums">{NUMS}</div><a class="btn" href="#">在 Accio Work 里照着做</a>
<h2>怎么做的</h2>{''.join(f'<details{" open" if i==0 else ""}><summary>{e(s["prompt"])}</summary><p>{e(s["result"])}</p>{tbl(s["table"])}</details>' for i,s in enumerate(FRIDGE["steps"]))}
<h2>拿去改成你的</h2>{''.join(f'<div class="pr">{mark(r["prompt"])}<button data-copy="{e(r["prompt"])}">复制提示词</button></div>' for r in FRIDGE["replay"][:3])}</div></div>
<section class="sec"><h2>接着看</h2><div class="wall">{more}</div></section></main>""")

# =============== 丙：商业杂志 ===============
CSS_C = """
:root{--ink:#141414;--sub:#666;--hi:#a4f0d6;--red:#e0402a;--se:"Songti SC","Noto Serif SC","Source Han Serif SC",STSong,SimSun,serif}
body{color:var(--ink);background:#fff}.w{max-width:1280px;margin:auto;padding-inline:max(20px,4vw)}
.nav{display:flex;align-items:center;justify-content:space-between;gap:24px;height:70px;font-size:15px}.nav div{display:flex;gap:28px}
.mast{border-block:1px solid var(--ink);display:flex;justify-content:space-between;gap:20px;overflow-x:auto;padding-block:11px;font-size:15px;scrollbar-width:none}.mast a{flex:none}.mast a:hover{color:var(--red)}
h1,h2,h3,.big{font-family:var(--se);font-weight:900;letter-spacing:-.01em}
.lead{position:relative;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(24px,4vw,60px);align-items:center;padding-block:36px 52px}.lead>img,.lead>a>img{width:100%;aspect-ratio:6/5;object-fit:cover}
.kick{font-size:15px;font-weight:600;color:var(--red)}.lead h1{margin-top:12px;font-size:clamp(36px,4.7vw,66px);line-height:1.18;text-wrap:balance}.lead p.d{margin-top:20px;font-size:18px;color:#333}.go{display:inline-flex;align-items:center;gap:8px;margin-top:24px;font-weight:600;border-bottom:2px solid var(--ink);padding-bottom:3px}
.hl{background:linear-gradient(transparent 62%,var(--hi) 62%)}
.cols{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:40px 32px;border-top:1px solid var(--ink);padding-block:36px}
.s{grid-column:span 4}.s img{width:100%;aspect-ratio:4/3;object-fit:cover;margin-bottom:16px}.s h3{font-size:24px;line-height:1.4}.s p{margin-top:8px;color:#444}.s small,.l small{display:block;margin-top:10px;font-size:14px;color:var(--sub)}.s.n .big{display:flex;align-items:center;aspect-ratio:4/3;margin-bottom:16px;font-size:clamp(64px,8vw,118px);line-height:1;letter-spacing:-.05em;background:var(--hi);padding-inline:24px}.s.n.r .big{background:var(--red);color:#fff}
.voice{background:#141414;color:#fff;padding-block:clamp(48px,6vw,84px)}.voice h2{font-size:clamp(28px,3.4vw,46px)}.vv{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px;margin-top:36px}.vv img{width:100%;aspect-ratio:4/5;object-fit:cover;filter:grayscale(1) contrast(1.05)}.vv a:hover img{filter:none}.vv b{display:block;margin-top:16px;font:900 24px/1.3 var(--se)}.vv small{font-size:14px;color:#aaa}.vv p{margin-top:10px;font-size:15px;color:#ddd}
.list{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:24px 60px;padding-block:clamp(48px,6vw,84px)}.list h2{font-size:clamp(28px,3.4vw,46px);line-height:1.25}.l{display:grid;grid-template-columns:140px minmax(0,1fr);gap:24px;align-items:center;padding-block:18px;border-top:1px solid #ccc}.l:first-child{border-color:var(--ink)}.l h3{font-size:22px;line-height:1.4}.l .big{font-size:42px;letter-spacing:-.03em;white-space:nowrap}.l small{margin-top:4px}
/* 详情 */
.ah{max-width:960px;margin:auto;padding-block:48px 34px;text-align:center}.ah h1{margin-top:14px;font-size:clamp(34px,5vw,66px);line-height:1.2;text-wrap:balance}.ah p.d{max-width:34em;margin:20px auto 0;font-size:19px;color:#333}.full{width:100%;height:min(68vh,680px);object-fit:cover}
.art{max-width:720px;margin:auto;padding-block:48px}.art p{font-size:18px;line-height:1.9}.art p+p{margin-top:20px}.art h2{margin:56px 0 18px;font-size:34px}.art .first::first-letter{float:left;font:900 68px/.95 var(--se);padding:6px 12px 0 0}
blockquote{margin:44px 0 18px;padding-left:0;font:900 25px/1.55 var(--se)}blockquote span{background:linear-gradient(transparent 60%,var(--hi) 60%);-webkit-box-decoration-break:clone;box-decoration-break:clone}
.pair{margin:28px calc(50% - min(50vw - 20px,480px))}.pair img{width:100%;aspect-ratio:3/2;object-fit:cover}
.fig{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-block:1px solid var(--ink);margin-block:8px 0}.fig div{padding:18px 8px 16px 0;font-size:14px;color:var(--sub)}.fig b{display:block;font:900 44px/1.1 var(--se);color:var(--ink)}
.art .tbl{margin-top:20px;border-block:1px solid var(--ink)}th,td{padding:10px 12px 10px 0;border-top:1px solid #ddd}th{border:0}
.pr{padding-block:20px;border-top:1px solid #ccc}.pr mark{background:linear-gradient(transparent 60%,var(--hi) 60%);font-weight:600}.pr button{margin-top:10px;padding:4px 0;font-size:15px;font-weight:600;color:var(--red)}
@media(max-width:860px){.lead,.list{grid-template-columns:minmax(0,1fr)}.s{grid-column:span 6}.vv{grid-template-columns:repeat(2,minmax(0,1fr))}.nav div a:not(:last-child){display:none}}@media(max-width:560px){.s{grid-column:span 12}.l{grid-template-columns:104px minmax(0,1fr);gap:14px}.l .big{font-size:24px}.l h3{font-size:18px}.fig{grid-template-columns:repeat(2,minmax(0,1fr))}.vv{gap:24px 14px}blockquote{font-size:21px}.art p{font-size:17px}}
"""
NAV_C = f'<nav class="nav w">{LOGO.format("c-home.html")}<div><a href="#">案例</a><a href="#">指南</a><a href="#">入门</a><a href="#">免费下载</a></div></nav><div class="w"><div class="mast">{"".join(f"<a href=#>{x}</a>" for x in SHORT.values())}</div></div>'
sc = lambda c, i: f'<a class="s" href="c-case.html">{pic(c, i)}<h3>{e(c["title"])}</h3><p>{e(c["summary"])}</p><small>{SHORT[c["stage"]]} · {e(c["industry"])}</small></a>'
sn = lambda c, v, r="": f'<a class="s n {r}" href="c-case.html"><div class="big">{v}</div><h3>{e(c["title"])}</h3><p>{e(c["summary"])}</p><small>{SHORT[c["stage"]]} · {e(c["industry"])}</small></a>'
ln = lambda c, v: f'<a class="l" href="c-case.html"><span class="big">{v}</span><div><h3>{e(c["title"])}</h3><small>{SHORT[c["stage"]]} · {e(c["industry"])}</small></div></a>'
out("c-home.html", "示例丙 首页", CSS_C, f"""{NAV_C}<main><article class="w lead"><a href="c-case.html">{pic(FRIDGE,5,960)}</a><div><p class="kick">图片视频</p><h1><span class="hl">一台白牌冰箱</span>，改成越野新款</h1><p class="d">{e(FRIDGE["summary"])}</p><a class="go" href="c-case.html">读这个案例 {GO}</a></div></article>
<section class="w"><div class="cols">{sc(STONE,5)}{sn(INQ,"181")}{sc(RIBBON,3)}{sn(ADS,"−62%","r")}{sc(AUTO,1)}{sc(PATCH,4)}</div></section>
<section class="voice"><div class="w"><h2>他们是谁，怎么做成的</h2><div class="vv">{''.join(f'<a href="#">{face(p["name"])}<b>{p["name"]}</b><small>{e(p["role"])}</small><p>{e(p["text"])}</p></a>' for p in PEOPLE)}</div></div></section>
<section class="w list"><h2>没有图，<br>但数字会说话</h2><div>{ln(MKT,"8 个来源")}{ln(WEB,"30+ 词")}{ln(INQ,"181 条")}{ln(ADS,"−62%")}</div></section></main>""")
art = ""
for i, s in enumerate(FRIDGE["steps"]):
    im = "".join(pic(FRIDGE, k, 960) for k in SHOTS.get(i, []))
    art += f'<blockquote><span>{e(s["prompt"])}</span></blockquote><p>{e(s["result"])}</p>' + (f'<div class="pair">{im}</div>' if im else tbl(s["table"]))
out("c-case.html", "示例丙 案例详情", CSS_C, f"""{NAV_C}<main><header class="w"><div class="ah"><p class="kick">图片视频 · 汽配</p><h1>{e(FRIDGE["title"])}</h1><p class="d">{e(FRIDGE["summary"])}</p></div></header>{pic(FRIDGE,5,960,"full")}
<div class="w"><div class="art"><p class="first">{e(FRIDGE["background"])}</p><div class="fig" style="margin-top:36px">{NUMS}</div><h2>他说了什么，得到了什么</h2>{art}<h2>换成你的产品</h2>{''.join(f'<div class="pr"><p>{mark(r["prompt"])}</p><button data-copy="{e(r["prompt"])}">复制提示词</button></div>' for r in FRIDGE["replay"])}</div></div></main>""")

# =============== 对比页 ===============
rows = [("a", "甲　官网同款", "柔和青绿渐变、粗黑标题、统一设计的封面。和 Accio Work 官网是一家的。"),
        ("b", "乙　作品墙", "打开就是满屏成品图，文字很少。适合突出做图能力。"),
        ("c", "丙　商业杂志", "大图加宋体标题，像读商业报道。适合突出商家故事。")]
out("index.html", "案例库设计示例", """
body{background:#ececee;color:#111}main{max-width:1500px;margin:auto;padding:36px max(16px,3vw) 60px}h1{font-size:30px;letter-spacing:-.02em}section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:26px}h2{font-size:22px}p{color:#555;font-size:15px;min-height:52px}
.f{position:relative;margin-top:12px;border-radius:14px;overflow:hidden;background:#fff;aspect-ratio:1440/1500;box-shadow:0 12px 30px -18px rgba(0,0,0,.4)}.f iframe{border:0;width:1440px;height:1500px;transform-origin:0 0;pointer-events:none}.f a{position:absolute;inset:0}nav{display:flex;gap:10px;margin-top:12px}nav a{flex:1;text-align:center;padding:10px;border-radius:10px;background:#111;color:#fff;font-weight:600;font-size:15px}nav a+a{background:#fff;color:#111}@media(max-width:760px){section{grid-template-columns:minmax(0,1fr)}p{min-height:0}}
""", "<main><h1>案例库设计示例，三选一</h1><section>" + "".join(f'<div><h2>{a}</h2><p>{b}</p><div class="f"><iframe src="{k}-home.html" title="{a}" tabindex="-1"></iframe><a href="{k}-home.html" aria-label="打开{a}首页"></a></div><nav><a href="{k}-home.html">看首页</a><a href="{k}-case.html">看案例页</a></nav></div>' for k, a, b in rows)
    + "</section></main><script>function z(){document.querySelectorAll('.f').forEach(function(f){f.firstChild.style.transform='scale('+f.clientWidth/1440+')'})}z();addEventListener('resize',z)</script>")
print("已生成")
