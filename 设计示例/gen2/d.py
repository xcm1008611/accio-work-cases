"""丁：门户式。白底、细线分区；先选手上的事，再看难题、案例和指南。"""
from .common import *

CSS = """
:root{ /* 白底门户：墨色字、细线、一处品牌绿；数字用窄体 */
  --ink:#0f1a17;--sub:#56645e;--mute:#87938d;--line:#e2e8e5;--soft:#f4f7f5;--g:#0c9a6a;--g2:#0aa2b4;--tint:#e7f7ef}
body{color:var(--ink);background:#fff}
.w{max-width:1240px;margin:auto;padding-inline:max(20px,3.5vw)}
.nav{border-bottom:1px solid var(--line)}.nav .w{display:flex;align-items:center;height:64px}
.brand{margin-right:26px}
.l{position:relative;padding:0 14px;line-height:64px;font-size:15px;color:var(--sub);white-space:nowrap}.l:hover{color:var(--ink)}
.l.on{color:var(--ink);font-weight:600}.l.on::after{content:"";position:absolute;inset:auto 14px -1px;height:2px;background:var(--g)}
.find{display:flex;align-items:center;gap:8px;margin-left:auto;width:230px;height:38px;padding:0 12px;border-radius:10px;background:var(--soft);color:var(--mute)}.find input{width:100%;font-size:14px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:44px;padding:0 20px;border-radius:11px;background:var(--ink);color:#fff;font-weight:600;font-size:15px;white-space:nowrap}
.btn.o{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px #cfd8d4}.btn.gr{background:var(--g)}.nav .btn{height:38px;margin-left:12px}
h2{font-size:clamp(22px,2.4vw,30px);line-height:1.3;font-weight:800;letter-spacing:-.02em}
/* 首屏 */
.hero{overflow:hidden;text-align:center;padding-top:clamp(44px,5.6vw,80px);border-bottom:1px solid var(--line);background:radial-gradient(1000px 440px at 50% -140px,#d6f5e8 0,transparent 70%),linear-gradient(#fff,#f5f9f7)}
.hero h1{font-size:clamp(32px,4.6vw,58px);line-height:1.2;font-weight:800;letter-spacing:-.03em}
.stats{display:flex;justify-content:center;gap:clamp(22px,5vw,76px);margin-top:34px}
.stats b{display:block;font:700 clamp(30px,3.6vw,46px)/1.1 var(--num);background:linear-gradient(110deg,var(--g),var(--g2));-webkit-background-clip:text;background-clip:text;color:transparent}
.stats span{font-size:14px;color:var(--sub)}
.cta{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin-top:34px}
.fan{display:flex;justify-content:center;align-items:flex-start;height:clamp(200px,21vw,290px);margin-top:clamp(44px,5vw,68px)}
.po{flex:none;width:clamp(138px,16.5vw,226px);margin-inline:-16px;padding:8px;border-radius:18px;background:#fff;text-align:left;box-shadow:0 0 0 1px rgba(15,26,23,.06),0 26px 50px -26px rgba(10,60,45,.5)}
.po p{padding:6px 8px 10px;font-size:13px;line-height:1.4;color:var(--sub);white-space:nowrap}.po b{display:block;font:700 clamp(18px,1.9vw,24px)/1.25 var(--num);color:var(--ink)}
.po img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:12px}
.po:nth-child(1){transform:translateY(58px) rotate(-13deg)}.po:nth-child(2){transform:translateY(22px) rotate(-6.5deg);z-index:1}.po:nth-child(3){z-index:2;transform:scale(1.06)}
.po:nth-child(4){transform:translateY(22px) rotate(6.5deg);z-index:1}.po:nth-child(5){transform:translateY(58px) rotate(13deg)}
.po:nth-child(n+4) p{text-align:right}
/* 分区 */
.sec{padding-block:clamp(48px,6vw,84px)}.hd{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin-bottom:22px}
.more{display:inline-flex;align-items:center;gap:4px;font-size:15px;font-weight:600;color:var(--g);white-space:nowrap}
.tabs{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;padding:2px}
.tab{flex:none;display:flex;align-items:center;gap:8px;height:44px;padding:0 16px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line);font-size:15px;color:var(--sub)}
.tab small{font:600 13px var(--num);color:var(--mute)}.tab:hover{color:var(--ink);box-shadow:inset 0 0 0 1px #b9c6c0}
.tab[aria-selected=true]{background:var(--ink);box-shadow:none;color:#fff;font-weight:600}.tab[aria-selected=true] small{color:rgba(255,255,255,.62)}
.pane{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,9fr);gap:18px;margin-top:18px}.pane[hidden]{display:none}
.pain{display:flex;flex-direction:column;gap:14px;padding:24px;border-radius:16px;background:var(--soft)}
.pain h3{font-size:14px;font-weight:600;color:var(--sub)}.pain ul{display:flex;flex-direction:column;gap:12px}
.pain li{position:relative;padding-left:18px;font-size:16px;line-height:1.55}.pain li::before{content:"";position:absolute;left:0;top:.6em;width:7px;height:7px;border-radius:50%;background:var(--g)}
.guide{display:flex;align-items:center;gap:14px;margin-top:auto;padding:14px 16px;border-radius:12px;background:#fff;box-shadow:0 0 0 1px var(--line)}.guide:hover{box-shadow:0 0 0 1px #b9c6c0}
.guide i{display:grid;place-items:center;width:40px;height:40px;border-radius:10px;background:var(--tint);color:var(--g);flex:none}
.guide span{flex:1}.guide small{display:block;font-size:13px;color:var(--mute);line-height:1.3}.guide b{display:block;margin-top:2px;font-size:15px;line-height:1.4}.guide>svg{color:var(--mute);flex:none}
.tops{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.cd{display:flex;flex-direction:column;border-radius:16px;background:#fff;box-shadow:0 0 0 1px var(--line);overflow:hidden;transition:box-shadow .2s,transform .2s}
.cd:hover{box-shadow:0 0 0 1px #b9c6c0,0 18px 34px -24px rgba(10,60,45,.55);transform:translateY(-2px)}
.cv{aspect-ratio:16/10;overflow:hidden;background:var(--soft)}.cv img{width:100%;height:100%;object-fit:cover}
.cv.n{display:flex;flex-direction:column;justify-content:center;padding-inline:22px;background:linear-gradient(135deg,#e7f7ef,#e4f3f7)}
.cd:nth-child(2) .cv.n{background:linear-gradient(135deg,#eaf1fb,#e4f3f7)}.cd:nth-child(3) .cv.n{background:linear-gradient(135deg,#f3f6e6,#e7f7ef)}
.cv.n b{font:700 clamp(30px,3.2vw,44px)/1.1 var(--num);letter-spacing:-.01em}.cv.n span{margin-top:4px;font-size:14px;color:#3b5248}
.cd .t{display:flex;flex-direction:column;gap:12px;flex:1;padding:16px 18px 18px}.cd h3{font-size:16px;line-height:1.5;font-weight:600}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto}.tags span{padding:1px 9px;border-radius:6px;background:var(--soft);font-size:13px;color:var(--sub)}
.band{background:var(--soft);border-block:1px solid var(--line)}
.ppl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.pp{display:flex;gap:18px;padding:22px;border-radius:16px;background:#fff;box-shadow:0 0 0 1px var(--line)}.pp img{width:76px;height:76px;border-radius:14px;object-fit:cover;flex:none}
.pp b{font-size:17px}.pp small{margin-left:8px;font-size:14px;color:var(--sub)}.pp p{margin-top:6px;font-size:15px;line-height:1.65;color:#2f3d37}
.s4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;counter-reset:s}
.s4 li{counter-increment:s;padding:20px 22px 24px;border-radius:16px;box-shadow:inset 0 0 0 1px var(--line);font-size:16px;font-weight:600;line-height:1.5}
.s4 li::before{content:"0" counter(s);display:block;margin-bottom:26px;font:700 26px/1 var(--num);color:var(--g)}
.ft{display:flex;align-items:center;gap:26px;padding-block:28px;border-top:1px solid var(--line);font-size:14px;color:var(--sub)}.ft .brand{margin-right:auto}
/* 案例页 */
.head{padding-block:30px 38px;border-bottom:1px solid var(--line);background:linear-gradient(#f5f9f7,#fff)}
.crumb{font-size:14px;color:var(--mute)}.crumb a{color:var(--sub)}.crumb a:hover{color:var(--g)}
.head h1{max-width:22em;margin-top:14px;font-size:clamp(28px,3.4vw,42px);line-height:1.25;font-weight:800;letter-spacing:-.025em}
.lead{max-width:44em;margin-top:14px;font-size:17px;color:var(--sub)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}.chips span{padding:3px 12px;border-radius:8px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);font-size:14px;color:#37463f}
.acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.doc{display:grid;grid-template-columns:150px minmax(0,1fr) 300px;gap:clamp(28px,3.6vw,52px);align-items:start;padding-block:40px 84px}
.toc{position:sticky;top:24px;display:flex;flex-direction:column;border-left:1px solid var(--line);font-size:14px}
.toc a{margin-left:-1px;padding:7px 14px;border-left:2px solid transparent;color:var(--sub)}.toc a:hover{color:var(--ink)}.toc a.on{border-color:var(--g);color:var(--ink);font-weight:600}
.main section+section{margin-top:52px}.main h2{margin-bottom:16px;font-size:24px}.main p{font-size:16px;line-height:1.8;color:#25322d}
.ba{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.ba div{padding:20px 22px;border-radius:14px;background:var(--soft)}.ba div+div{background:var(--tint)}
.ba h3{margin-bottom:8px;font-size:14px;font-weight:600;color:var(--sub)}.ba div+div h3{color:#0a7450}
.ba li{display:flex;gap:10px;padding-block:5px;font-size:15px;line-height:1.6}.ba svg{flex:none;margin-top:4px;color:var(--mute)}.ba div+div svg{color:var(--g)}
.st{display:grid;grid-template-columns:36px minmax(0,1fr);gap:16px;padding-block:24px;border-top:1px solid var(--line)}.st:first-child{padding-top:4px;border-top:0}
.st>i{width:36px;height:36px;border-radius:10px;background:var(--ink);color:#fff;font:700 16px/36px var(--num);text-align:center}
.say{padding:14px 18px;border-radius:0 12px 12px 0;border-left:3px solid var(--g);background:var(--soft);font-size:16px;font-weight:600;line-height:1.65}
.st p{margin-top:12px}.st img{width:100%;margin-top:14px;border-radius:12px;aspect-ratio:3/2;object-fit:cover}
.tbl{margin-top:14px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line)}th{padding:9px 14px;font-size:14px;font-weight:600;color:var(--sub);background:var(--soft)}th:first-child{border-radius:12px 0 0}th:last-child{border-radius:0 12px 0 0}
td{padding:9px 14px;border-top:1px solid var(--line);font-size:14px;line-height:1.6}
.pr{display:flex;align-items:flex-start;gap:16px;padding:16px 18px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line)}.pr+.pr{margin-top:10px}
.pr p{flex:1;font-size:15px;line-height:1.75}.pr mark{padding:1px 6px;border-radius:6px;background:var(--tint);color:#0a7450;font-weight:600}
.pr button{flex:none;height:34px;padding:0 14px;border-radius:8px;box-shadow:inset 0 0 0 1px #cfd8d4;font-size:14px;font-weight:600}.pr button:hover{background:var(--soft)}
.pit li{position:relative;padding:12px 16px 12px 46px;border-radius:12px;background:#fff7ea;font-size:15px;line-height:1.65}.pit li+li{margin-top:8px}
.pit li::before{content:"!";position:absolute;left:16px;top:15px;width:18px;height:18px;border-radius:50%;background:#e59a2e;color:#fff;font:700 13px/18px var(--num);text-align:center}
details{border-top:1px solid var(--line)}details:last-child{border-bottom:1px solid var(--line)}
summary{position:relative;padding:14px 34px 14px 0;font-weight:600;cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}
summary::after{content:"+";position:absolute;right:4px;top:12px;font-size:22px;font-weight:400;line-height:1.3;color:var(--mute)}[open]>summary::after{content:"−"}details p{padding-bottom:16px;font-size:15px!important}
.side{position:sticky;top:24px;display:flex;flex-direction:column;gap:16px}.box{padding:20px;border-radius:16px;box-shadow:inset 0 0 0 1px var(--line)}
.box h3{margin-bottom:14px;font-size:14px;font-weight:600;color:var(--sub)}
.nums{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}.nums b{display:block;font:700 32px/1.1 var(--num)}.nums span{display:block;margin-top:4px;font-size:13px;line-height:1.4;color:var(--sub)}
.thumbs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.thumbs img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px}
.side .guide{margin:0}
@media(max-width:1080px){.doc{grid-template-columns:minmax(0,1fr) 280px}.toc{display:none}.l:not(.on){display:none}}
@media(max-width:900px){.pane{grid-template-columns:minmax(0,1fr)}.s4{grid-template-columns:repeat(2,minmax(0,1fr))}.ppl{grid-template-columns:minmax(0,1fr)}
  .doc{grid-template-columns:minmax(0,1fr)}.side{position:static;order:-1}.thumbs{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media(max-width:640px){.find{display:none}.nav .btn{margin-left:auto}.tops{grid-template-columns:minmax(0,1fr)}.stats{flex-wrap:wrap;gap:18px 0}.stats div{width:50%}
  .po:nth-child(1),.po:nth-child(5){display:none}.po{width:36vw}.fan{height:46vw}.ba{grid-template-columns:minmax(0,1fr)}.pr{flex-direction:column}.thumbs{grid-template-columns:repeat(3,minmax(0,1fr))}
  .ft a:not(.brand){display:none}.pp{padding:18px;gap:14px}.pp img{width:56px;height:56px}}
"""

NAV = (f'<header class="nav"><div class="w">{LOGO.format("d-home.html", "logo.svg")}<a class="l {{0}}" href="d-home.html">首页</a><a class="l {{1}}" href="d-case.html">用户案例</a>'
       f'<a class="l" href="#">实践指南</a><a class="l" href="#">商家故事</a><a class="l" href="#">新手入门</a>'
       f'<label class="find">{I("search", 18)}<input placeholder="搜案例" aria-label="搜案例"></label><a class="btn" href="#">免费下载</a></div></header>')
FOOT = f'<footer class="ft w">{LOGO.format("d-home.html", "logo.svg")}<a href="#">帮助中心</a><a href="#">智能体市场</a><a href="#">价格</a></footer>'

PAIN = {
    "research": ["想进新品类，不知道从哪个价位切入", "曝光低、询盘少，说不清和同行差在哪", "想在同行囤货前押中下一批爆款"],
    "listing": ["几百个产品标题堆词，曝光上不去", "一批 1688 货源要快速做成英文草稿", "敏感类目，怕图片和文案踩合规红线"],
    "visual": ["没有摄影棚和美工，主图详情图凑不齐", "几百个商品只有图、没有视频", "店铺装修普通，想按市场重做海报"],
    "inquiry": ["每月上百条询盘，分不清先回谁", "流量不差却不成单，不知道卡在哪", "几百个沉睡老客户，想在大促前唤醒"],
    "ops": ["访客和询盘连续下滑，说不清原因", "点击单价越来越高，很多产品零点击", "一个人管一两家店，数据看不过来"],
    "growth": ["想做独立站接询盘，不知道要准备什么", "客户名单一大堆，分不清谁是真买家", "想主动发开发信，又怕进垃圾箱"],
    "supply": ["没有工厂，要从 1688 拿货上国际站", "看到爆款想找工厂，又怕利润算不清", "供应商名单一堆，不知道先跟哪家"],
}
TOP = {
    "research": [("HAT", 0), ("MKT", None), ("DIAG", None)], "listing": [("WIG", 0), ("GIFT", 0), ("P556", None)],
    "visual": [("FRIDGE", 0), ("STONE", 5), ("PATCH", 4)], "inquiry": [("INQ", None), ("I887", None), ("R702", None)],
    "ops": [("ADS", None), ("DAILY", None), ("ADS2", None)], "growth": [("WEB", 0), ("TOILET", 3), ("WA", None)],
    "supply": [("AUTO", 1), ("SUP22", None), ("AMZ", None)],
}


def card(k, i=None):
    c = C[k]
    cv = f'<div class="cv">{pic(c, i)}</div>' if i is not None else f'<div class="cv n"><b>{e(BIG[k][0])}</b><span>{e(BIG[k][1])}</span></div>'
    return (f'<a class="cd" href="d-case.html">{cv}<div class="t"><h3>{e(c["title"])}</h3>'
            f'<p class="tags"><span>{SHORT[c["stage"]]}</span><span>{e(c["industry"])}</span><span>{c["prompt_count"]} 轮对话</span></p></div></a>')


def guide(sid):
    g = GUIDES[sid]
    return f'<a class="guide" href="#"><i>{I("book")}</i><span><small>实践指南 · {len(g["steps"])} 步</small><b>{e(g["title"])}</b></span>{I("go", 18)}</a>'


def build():
    po = lambda k, i: f'<a class="po" href="d-case.html"><p><b>{e(BIG[k][0])}</b>{e(BIG[k][1])}</p>{pic(C[k], i, 480)}</a>'
    tabs = "".join(f'<button class="tab" role="tab" data-s="{s["id"]}" aria-selected="{"true" if s["id"] == "visual" else "false"}">{I(s["icon"], 18)}{s["short"]}<small>{ST_N[s["id"]]:,}</small></button>' for s in STAGES)
    panes = "".join(
        f'<div class="pane" id="p-{s["id"]}"{"" if s["id"] == "visual" else " hidden"}><div class="pain"><h3>常见难题</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in PAIN[s["id"]])}</ul>{guide(s["id"])}</div>'
        f'<div class="tops">{"".join(card(k, i) for k, i in TOP[s["id"]])}</div></div>' for s in STAGES)
    out("d-home.html", "示例丁 首页", CSS, f"""{NAV.format("on", "")}
<main><section class="hero"><div class="w"><h1>国际站商家的 AI 实战案例库</h1>
<div class="stats"><div><b>{N_ALL}</b><span>个案例</span></div><div><b>{N_ZH}</b><span>篇中文全文</span></div><div><b>{len(STAGES)}</b><span>个业务环节</span></div><div><b>{len(IND_N)}</b><span>个行业</span></div></div>
<p class="cta"><a class="btn" href="#pick">按手上的事找</a><a class="btn o" href="#">看实践指南</a></p>
<div class="fan">{po("STONE", 5)}{po("PATCH", 4)}{po("FRIDGE", 0)}{po("AUTO", 1)}{po("RIBBON", 0)}</div></div></section>
<section class="sec w" id="pick"><div class="hd"><h2>你手上是哪件事</h2><a class="more" href="#">全部 {N_ALL} 个案例 {I("go", 16)}</a></div>
<div class="tabs" role="tablist">{tabs}</div>{panes}</section>
<section class="sec band"><div class="w"><div class="hd"><h2>他们已经做成了</h2><a class="more" href="#">全部商家故事 {I("go", 16)}</a></div>
<div class="ppl">{"".join(f'<a class="pp" href="#">{face(p["name"])}<div><b>{p["name"]}</b><small>{e(p["role"])}</small><p>{e(p["text"])}</p></div></a>' for p in PEOPLE)}</div></div></section>
<section class="sec w"><div class="hd"><h2>第一次用？半小时跑通第一个任务</h2><a class="btn gr" href="#">免费下载</a></div>
<ol class="s4">{"".join(f"<li>{e(x['title'])}</li>" for x in SITE["start"]["sections"])}</ol></section></main>{FOOT}""",
        "document.querySelectorAll('.tab').forEach(function(t){t.addEventListener('click',function(){document.querySelectorAll('.tab').forEach(function(x){x.setAttribute('aria-selected',x===t)});"
        "document.querySelectorAll('.pane').forEach(function(p){p.hidden=p.id!=='p-'+t.dataset.s})})})")

    f = FRIDGE
    steps = ""
    for i, s in enumerate(f["steps"]):
        im = "".join(pic(f, k, 960) for k in SHOTS.get(i, []))
        steps += f'<li class="st"><i>{i + 1}</i><div><div class="say">{e(s["prompt"])}</div><p>{e(s["result"])}</p>{tbl(s.get("table"))}{im}</div></li>'
    li = lambda xs, k: "".join(f"<li>{I(k, 16, 2.2)}<span>{e(x)}</span></li>" for x in xs)
    out("d-case.html", "示例丁 案例详情", CSS, f"""{NAV.format("", "on")}
<header class="head"><div class="w"><p class="crumb"><a href="d-home.html">首页</a> / <a href="#">用户案例</a> / {SHORT[f["stage"]]}</p><h1>{e(f["title"])}</h1><p class="lead">{e(f["summary"])}</p>
<p class="chips"><span>{SHORT[f["stage"]]}</span><span>{e(f["industry"])}</span><span>{e("、".join(f["platforms"]))}</span><span>{f["prompt_count"]} 轮对话</span><span>{e(f["updated"])} 更新</span></p>
<p class="acts"><a class="btn gr" href="#">在 Accio Work 里照着做</a><a class="btn o" href="#">英文原文</a></p></div></header>
<div class="doc w"><nav class="toc" aria-label="本页目录"><a href="#bg">背景</a><a href="#ba">前后对比</a><a href="#steps">做法</a><a href="#prompts">提示词</a><a href="#pit">避坑</a><a href="#faq">常见问题</a></nav>
<main class="main"><section id="bg"><h2>背景</h2><p>{e(f["background"])}</p></section>
<section id="ba"><h2>前后对比</h2><div class="ba"><div><h3>之前</h3><ul>{li(f["before"], "no")}</ul></div><div><h3>之后</h3><ul>{li(f["after"], "ok")}</ul></div></div></section>
<section id="steps"><h2>做法，共 {len(f["steps"])} 步</h2><ol>{steps}</ol></section>
<section id="prompts"><h2>换成你的产品</h2>{"".join(f'<div class="pr"><p>{mark(r["prompt"])}</p><button data-copy="{e(r["prompt"])}">复制</button></div>' for r in f["replay"])}</section>
<section id="pit"><h2>避坑</h2><ul class="pit">{"".join(f"<li>{e(x)}</li>" for x in f["pitfalls"])}</ul></section>
<section id="faq"><h2>常见问题</h2>{"".join(f'<details{" open" if i == 0 else ""}><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for i, q in enumerate(f["faq"]))}</section></main>
<aside class="side"><div class="box"><h3>成果</h3><div class="nums">{"".join(f'<div><b>{e(m["value"])}</b><span>{e(m["label"])}</span></div>' for m in f["metrics"])}</div></div>
<div class="box"><h3>成品图</h3><div class="thumbs">{"".join(pic(f, i, 480) for i in range(len(f["images"])))}</div></div>{guide(f["stage"])}</aside></div>
<section class="sec band"><div class="w"><div class="hd"><h2>同环节的案例</h2><a class="more" href="#">更多{SHORT[f["stage"]]}案例 {I("go", 16)}</a></div><div class="tops">{card("STONE", 5)}{card("PATCH", 4)}{card("RIBBON", 0)}</div></div></section>{FOOT}""",
        "var ls=[].slice.call(document.querySelectorAll('.toc a')),ss=ls.map(function(a){return document.querySelector(a.getAttribute('href'))});"
        "function on(){var k=0;ss.forEach(function(s,i){if(s.getBoundingClientRect().top<140)k=i});ls.forEach(function(a,i){a.classList.toggle('on',i===k)})}on();addEventListener('scroll',on,{passive:true})")
