"""庚：模板市场。左边按环节、行业筛，右边一格一个案例，点开就能照着做。"""
from .common import *

CSS = """
:root{ /* 模板市场：像工具一样的白底界面，左栏筛选、右边网格；七个环节各有一个固定颜色，主操作用品牌里的蓝 */
  --ink:#14181b;--sub:#5b666e;--mute:#8c969d;--line:#e6eaed;--soft:#f4f6f7;--a:#0a7fd0;--abg:#e7f3fc;
  --research:#7566e8;--listing:#0e9f6e;--visual:#0a7fd0;--inquiry:#e0842a;--ops:#d2456c;--growth:#10a0a6;--supply:#84951c}
body{color:var(--ink);background:#fff}
.app{display:grid;grid-template-columns:256px minmax(0,1fr);min-height:100vh}
.side{position:sticky;top:0;display:flex;flex-direction:column;gap:20px;height:100vh;padding:18px 14px;border-right:1px solid var(--line);background:#fafbfb;overflow-y:auto;scrollbar-width:thin}
.side .brand{padding:6px 10px 0}.grp{display:flex;flex-direction:column;gap:1px}.grp h4{padding:0 10px 6px;font-size:13px;font-weight:600;color:var(--mute)}
.i{display:flex;align-items:center;gap:10px;height:36px;padding:0 10px;border-radius:9px;font-size:15px;color:#2f393f}.i:hover{background:#eef1f3}
.i svg{color:var(--mute);flex:none}.i small{margin-left:auto;font:500 13px var(--num);color:var(--mute)}
.i.on{background:var(--abg);color:var(--a);font-weight:600}.i.on svg,.i.on small{color:var(--a)}
.dot{width:8px;height:8px;margin-inline:6px;border-radius:50%;background:var(--c);flex:none}
.s-research{--c:var(--research)}.s-listing{--c:var(--listing)}.s-visual{--c:var(--visual)}.s-inquiry{--c:var(--inquiry)}.s-ops{--c:var(--ops)}.s-growth{--c:var(--growth)}.s-supply{--c:var(--supply)}
.btn{display:flex;align-items:center;justify-content:center;gap:8px;height:46px;padding:0 20px;border-radius:12px;background:var(--a);color:#fff;font-weight:600;font-size:15px;white-space:nowrap}
.btn.o{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px #d3dade}.btn.k{background:var(--ink)}.side .btn{margin-top:auto;flex:none}
.main{padding:20px clamp(18px,2.6vw,38px) 64px}
.bar{display:flex;align-items:center;gap:14px}.find{display:flex;align-items:center;gap:10px;flex:1;max-width:560px;height:44px;padding:0 14px;border-radius:12px;background:var(--soft);color:var(--mute)}.find input{flex:1;font-size:15px}
.mt{display:none}
.banner{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:28px;margin-top:20px;padding:30px 36px;border-radius:20px;background:linear-gradient(115deg,#e6f2fd,#e3f7f2 62%,#f0faec);overflow:hidden}
.banner h1{font-size:clamp(24px,2.6vw,34px);line-height:1.3;font-weight:800;letter-spacing:-.02em}
.st{display:flex;flex-wrap:wrap;gap:8px 26px;margin-top:16px;font-size:15px;color:var(--sub)}.st b{margin-right:6px;font:700 22px var(--num);color:var(--ink)}
.pile{display:flex;padding-right:10px}.pile img{width:132px;aspect-ratio:1;object-fit:cover;border-radius:16px;border:4px solid #fff;box-shadow:0 14px 28px -14px rgba(20,60,80,.5)}
.pile img:nth-child(1){transform:rotate(-7deg) translateY(6px)}.pile img:nth-child(2){margin-inline:-26px;z-index:1;transform:translateY(-6px)}.pile img:nth-child(3){transform:rotate(7deg) translateY(6px)}
.filt{display:flex;align-items:center;gap:12px;margin-top:26px}.seg{display:flex;padding:3px;border-radius:11px;background:var(--soft)}
.seg a{padding:5px 14px;border-radius:8px;font-size:14px;color:var(--sub);white-space:nowrap}.seg small{margin-left:5px;font:500 13px var(--num);color:var(--mute)}
.seg .on{background:#fff;color:var(--ink);font-weight:600;box-shadow:0 1px 2px rgba(20,24,27,.14)}
.sort{display:flex;align-items:center;gap:4px;margin-left:auto;height:36px;padding:0 12px;border-radius:9px;box-shadow:inset 0 0 0 1px var(--line);font-size:14px;color:var(--sub);white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:26px 18px;margin-top:18px}
.cd{display:flex;flex-direction:column;gap:10px}
.cv{position:relative;aspect-ratio:4/3;border-radius:14px;overflow:hidden;background:var(--soft)}.cv::after{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1px rgba(20,24,27,.07);pointer-events:none}
.cv img{width:100%;height:100%;object-fit:cover;transition:transform .4s}.cd:hover .cv img{transform:scale(1.04)}
.cv.n{display:flex;flex-direction:column;justify-content:center;gap:6px;padding-inline:22px;background:color-mix(in srgb,var(--c) 11%,#fff)}
.cv.n strong{font:700 clamp(34px,3vw,44px)/1 var(--num);color:color-mix(in srgb,var(--c) 62%,#14181b)}.cv.n span{font-size:14px;color:#3d4a52}
.use{position:absolute;right:10px;bottom:10px;z-index:1;display:flex;align-items:center;gap:4px;height:32px;padding:0 12px;border-radius:9px;background:#fff;font-size:13px;font-weight:600;color:var(--ink);box-shadow:0 4px 14px rgba(0,0,0,.2);opacity:0;transform:translateY(4px);transition:opacity .2s,transform .2s}
.cd:hover .use,.cd:focus-visible .use{opacity:1;transform:none}
.cd h3{font-size:15px;line-height:1.5;font-weight:600}.cd:hover h3{color:var(--a)}
.m{display:flex;align-items:center;flex-wrap:wrap;gap:4px 10px;font-size:13px;color:var(--mute)}.m b{display:inline-flex;align-items:center;gap:6px;font-weight:500;color:var(--sub)}.m b::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--c)}
.pg{display:flex;justify-content:center;align-items:center;gap:6px;margin-top:40px}.pg a,.pg span{display:grid;place-items:center;min-width:36px;height:36px;padding:0 8px;border-radius:9px;font:500 14px var(--num);color:var(--sub)}
.pg a:hover{background:var(--soft)}.pg .on{background:var(--ink);color:#fff}
/* 案例页 */
.crumb{margin-top:22px;font-size:14px;color:var(--mute)}.crumb a{color:var(--sub)}.crumb a:hover{color:var(--a)}
.detail{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(300px,1fr);grid-template-areas:"gal info" "body info";column-gap:clamp(24px,3vw,48px);align-items:start;margin-top:16px}
.gal{grid-area:gal}.body{grid-area:body}.info{grid-area:info}
.big{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:18px;background:var(--soft)}
.strip{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:10px}.strip button{border-radius:10px;overflow:hidden;opacity:.6;transition:opacity .2s}.strip button:hover{opacity:1}
.strip img{width:100%;aspect-ratio:1;object-fit:cover}.strip [aria-current=true]{opacity:1;outline:2px solid var(--a);outline-offset:2px}
.info{position:sticky;top:20px;display:flex;flex-direction:column;gap:18px}.info h1{font-size:clamp(24px,2.4vw,32px);line-height:1.3;font-weight:800;letter-spacing:-.02em}
.lead{font-size:15px;line-height:1.75;color:var(--sub)}.do{display:flex;flex-direction:column;gap:10px}
.nums{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.nums div{padding:14px 16px;border-radius:12px;background:var(--soft)}
.nums b{display:block;font:700 28px/1.1 var(--num)}.nums span{display:block;margin-top:3px;font-size:13px;line-height:1.4;color:var(--sub)}
dl{display:grid;grid-template-columns:64px minmax(0,1fr);gap:10px 12px;padding-top:18px;border-top:1px solid var(--line);font-size:14px}dt{color:var(--mute)}dd a{color:var(--a)}
.blk{margin-top:40px}.blk h2{margin-bottom:6px;font-size:20px;font-weight:700}
.stp{display:grid;grid-template-columns:28px minmax(0,1fr);gap:14px;padding-block:16px;border-top:1px solid var(--line)}.stp:first-child{border-top:0}
.stp>i{width:28px;height:28px;border-radius:50%;background:var(--abg);color:var(--a);font:700 14px/28px var(--num);text-align:center}
.stp b{display:block;font-size:15px;font-weight:600;line-height:1.65}.stp p{margin-top:6px;font-size:14px;line-height:1.75;color:var(--sub)}
.tb summary{width:fit-content;margin-top:8px;font-size:13px;font-weight:600;color:var(--a);cursor:pointer}.tbl{margin-top:8px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line)}
table{font-size:13px}th{padding:7px 12px;background:var(--soft);font-weight:600;color:var(--sub)}th:first-child{border-radius:10px 0 0}th:last-child{border-radius:0 10px 0 0}td{padding:7px 12px;border-top:1px solid var(--line)}
.pr{display:flex;align-items:flex-start;gap:14px;margin-top:10px;padding:14px 16px;border-radius:12px;background:var(--soft)}.pr p{flex:1;font-size:14px;line-height:1.75}
.pr mark{padding:1px 6px;border-radius:6px;background:#fff;color:var(--a);font-weight:600;box-shadow:inset 0 0 0 1px #cfe5f6}
.pr button{flex:none;height:32px;padding:0 12px;border-radius:8px;background:#fff;box-shadow:inset 0 0 0 1px #d3dade;font-size:13px;font-weight:600}
@media(max-width:1100px){.pile{display:none}}
@media(max-width:860px){.app{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}.side{position:static;flex-direction:row;align-items:center;height:auto;padding:10px 16px;border-right:0;border-bottom:1px solid var(--line)}
  .side .grp{display:none}.side .brand{padding:0}.side .btn{height:38px;margin:0 0 0 auto}.main{padding-top:14px}
  .mt{display:flex;gap:8px;margin:14px -18px 0;padding-inline:18px;overflow-x:auto;scrollbar-width:none}.mt a{display:flex;align-items:center;flex:none;height:34px;padding:0 12px 0 6px;border-radius:99px;box-shadow:inset 0 0 0 1px var(--line);font-size:14px}
  .banner{padding:24px 22px}.detail{grid-template-columns:minmax(0,1fr);grid-template-areas:"gal" "info" "body"}.info{position:static;margin-top:24px}.sort{display:none}}
@media(max-width:560px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 12px}.cv.n{padding-inline:14px}.seg a{padding-inline:10px}.seg small{display:none}.pr{flex-direction:column}.strip{gap:6px}}
"""

stage_row = lambda s: f'<a class="i s-{s["id"]}" href="#"><i class="dot"></i>{s["short"]}<small>{ST_N[s["id"]]:,}</small></a>'
SIDE = (f'<aside class="side">{LOGO.format("g-home.html", "logo.svg")}'
        f'<nav class="grp"><a class="i on" href="g-home.html">{I("grid", 18)}全部案例<small>{N_ALL}</small></a><a class="i" href="#">{I("book", 18)}实践指南<small>{len(GUIDES)}</small></a><a class="i" href="#">{I("flag", 18)}新手入门</a></nav>'
        f'<nav class="grp"><h4>环节</h4>{"".join(stage_row(s) for s in STAGES)}</nav>'
        f'<nav class="grp"><h4>行业</h4>{"".join(f"""<a class="i" href="#">{e(k)}<small>{v:,}</small></a>""" for k, v in IND_N[:8])}</nav>'
        f'<a class="btn k" href="#">免费下载</a></aside>')
BAR = (f'<div class="bar"><label class="find">{I("search", 18)}<input placeholder="搜 {N_ALL} 个案例" aria-label="搜案例"></label></div>'
       f'<nav class="mt">{"".join(f"""<a class="s-{s["id"]}" href="#"><i class="dot"></i>{s["short"]}</a>""" for s in STAGES)}</nav>')
USE = f'<span class="use">照着做{I("go", 14, 2.2)}</span>'


def card(k, i=None):
    c = C[k]
    cv = (f'<div class="cv">{pic(c, i)}{USE}</div>' if i is not None
          else f'<div class="cv n"><strong>{e(BIG[k][0])}</strong><span>{e(BIG[k][1])}</span>{USE}</div>')
    return (f'<a class="cd s-{c["stage"]}" href="g-case.html">{cv}<h3>{e(c["title"])}</h3>'
            f'<p class="m"><b>{SHORT[c["stage"]]}</b><span>{e(c["industry"])}</span><span>{c["prompt_count"]} 轮</span></p></a>')


def build():
    f = FRIDGE
    cards = [("FRIDGE", 0), ("INQ", None), ("STONE", 5), ("ADS", None), ("AUTO", 1), ("WEB", 0), ("PATCH", 4), ("I887", None),
             ("RIBBON", 0), ("HS", None), ("LAMP", 1), ("WIG", 0), ("P556", None), ("RING", 0), ("SUP22", None), ("CURTAIN", 1)]
    pages = -(-len(ALL) // 24)
    out("g-home.html", "示例庚 首页", CSS, f"""<div class="app">{SIDE}<main class="main">{BAR}
<section class="banner"><div><h1>找一个和你生意相近的案例，照着做</h1>
<p class="st"><span><b>{N_ALL}</b>个案例</span><span><b>{N_ZH}</b>篇中文全文</span><span><b>{N_IMG}</b>个带成品图</span></p></div>
<div class="pile">{pic(C["STONE"], 5, 480)}{pic(f, 0, 480)}{pic(C["PATCH"], 4, 480)}</div></section>
<div class="filt"><div class="seg"><a class="on" href="#">全部<small>{N_ALL}</small></a><a href="#">中文全文<small>{N_ZH}</small></a><a href="#">有成品图<small>{N_IMG}</small></a></div>
<button class="sort">精选优先{I("down", 16)}</button></div>
<div class="grid">{"".join(card(k, i) for k, i in cards)}</div>
<nav class="pg" aria-label="翻页"><a class="on" href="#">1</a><a href="#">2</a><a href="#">3</a><span>…</span><a href="#">{pages}</a><a href="#" aria-label="下一页">{I("go", 16)}</a></nav></main></div>""")

    steps = ""
    for i, s in enumerate(f["steps"]):
        t = f'<details class="tb"><summary>看明细</summary>{tbl(s["table"])}</details>' if s.get("table") else ""
        steps += f'<li class="stp"><i>{i + 1}</i><div><b>{e(s["prompt"])}</b><p>{e(s["result"])}</p>{t}</div></li>'
    strip = "".join(f'<button data-full="{e(src(f, i, 960))}" aria-label="看第 {i + 1} 张" aria-current="{"true" if i == 0 else "false"}">{pic(f, i, 480)}</button>' for i in range(len(f["images"])))
    allp = e("\n\n".join(r["prompt"] for r in f["replay"]))
    out("g-case.html", "示例庚 案例详情", CSS, f"""<div class="app">{SIDE}<main class="main">{BAR}
<p class="crumb"><a href="g-home.html">全部案例</a> / <a href="#">{SHORT[f["stage"]]}</a> / {e(f["industry"])}</p>
<div class="detail"><div class="gal">{pic(f, 0, 960, "big")}<div class="strip">{strip}</div></div>
<div class="body"><section class="blk"><h2>做了什么</h2><ol>{steps}</ol></section>
<section class="blk"><h2>提示词，换成你的产品就能用</h2>{"".join(f'<div class="pr"><p>{mark(r["prompt"])}</p><button data-copy="{e(r["prompt"])}">复制</button></div>' for r in f["replay"])}</section></div>
<aside class="info"><p class="m s-{f["stage"]}"><b>{SHORT[f["stage"]]}</b></p><h1>{e(f["title"])}</h1><p class="lead">{e(f["summary"])}</p>
<div class="do"><a class="btn" href="#">在 Accio Work 里照着做</a><button class="btn o" data-copy="{allp}"><span>复制全部提示词</span></button></div>
<div class="nums">{"".join(f'<div><b>{e(m["value"])}</b><span>{e(m["label"])}</span></div>' for m in f["metrics"])}</div>
<dl><dt>行业</dt><dd>{e(f["industry"])}</dd><dt>平台</dt><dd>{e("、".join(f["platforms"]))}</dd><dt>对话</dt><dd>{f["prompt_count"]} 轮</dd><dt>更新</dt><dd>{e(f["updated"])}</dd><dt>来源</dt><dd><a href="#">英文原文</a></dd></dl></aside></div>
<section class="blk"><h2>相近的案例</h2><div class="grid">{card("STONE", 5)}{card("PATCH", 4)}{card("RIBBON", 0)}{card("CURTAIN", 1)}</div></section></main></div>""",
        "var big=document.querySelector('.big'),bs=document.querySelectorAll('.strip button');bs.forEach(function(b){b.addEventListener('click',function(){big.src=b.dataset.full;"
        "bs.forEach(function(x){x.setAttribute('aria-current',x===b)})})})")
