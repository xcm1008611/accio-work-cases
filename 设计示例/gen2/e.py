"""戊：深色展厅。近黑的墨绿底，成品图像展品一样打光；品牌标志里的青绿到蓝用来做光。"""
from .common import *

CSS = """
:root{ /* 深色展厅：墨绿黑底、细亮线分面；青绿到蓝的光只给重点字、数字和主按钮 */
  color-scheme:dark;--bg:#060b0a;--p1:#0c1514;--p2:#121d1b;--line:rgba(255,255,255,.1);--ink:#f2f7f5;--sub:#9db0a9;--mute:#6f827b;
  --c1:#8dffc0;--c2:#3fe6d2;--c3:#56b9ff;--grad:linear-gradient(100deg,var(--c1),var(--c2) 50%,var(--c3))}
body{color:var(--ink);background:var(--bg)}
.w{max-width:1240px;margin:auto;padding-inline:max(20px,3.5vw)}
.sky{background:radial-gradient(760px 460px at 50% -130px,rgba(63,230,210,.27),transparent 70%),radial-gradient(520px 380px at 88% -60px,rgba(86,185,255,.2),transparent 70%),radial-gradient(520px 380px at 10% -60px,rgba(141,255,192,.14),transparent 70%)}
.nav{display:flex;align-items:center;gap:30px;height:72px;font-size:15px}.nav .brand{margin-right:10px}.nav>a:not([class]){color:var(--sub)}.nav>a:not([class]):hover{color:var(--ink)}.nav .dl{margin-left:auto}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:44px;padding:0 22px;border-radius:99px;background:#fff;color:#06100e;font-weight:600;font-size:15px;white-space:nowrap}
.btn.g{background:var(--grad)}.btn.o{background:rgba(255,255,255,.06);color:var(--ink);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16)}
.gt{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
h1{font-size:clamp(36px,5.6vw,74px);line-height:1.14;font-weight:800;letter-spacing:-.035em}
h2{font-size:clamp(26px,3vw,40px);line-height:1.25;font-weight:800;letter-spacing:-.025em}
.sec{padding-top:clamp(64px,8vw,112px)}.hd{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin-bottom:30px}
.more{display:inline-flex;align-items:center;gap:4px;font-size:15px;font-weight:600;color:var(--c2);white-space:nowrap}
/* 首屏 */
.hero{text-align:center;padding-top:clamp(40px,6vw,84px)}
.pill{display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 16px;border-radius:99px;background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 1px var(--line);font-size:14px;color:var(--sub)}.pill b{font:700 15px var(--num);color:var(--ink)}
.hero h1{margin-top:22px}
.ask{display:flex;align-items:center;gap:12px;max-width:720px;margin:36px auto 0;padding:9px 9px 9px 24px;border-radius:20px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16),0 30px 80px -30px rgba(63,230,210,.45)}
.ask input{flex:1;height:46px;font-size:17px}.ask input::placeholder{color:var(--mute)}.ask button{display:grid;place-items:center;width:46px;height:46px;border-radius:14px;background:var(--grad);color:#04110e;flex:none}
.reel{display:flex;flex-direction:column;gap:16px;margin-top:clamp(44px,5.4vw,72px);overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.row{display:flex;gap:16px;width:max-content;animation:roll 80s linear infinite}.row.b{animation-direction:reverse;animation-duration:96s}.reel:hover .row{animation-play-state:paused}
@keyframes roll{to{transform:translateX(calc(-50% - 8px))}}
.sh{position:relative;flex:none;width:clamp(168px,16vw,236px);aspect-ratio:1;border-radius:20px;overflow:hidden;background:var(--p2)}
.sh img{width:100%;height:100%;object-fit:cover}.sh::after{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}
.sh span{position:absolute;inset:auto 0 0;padding:44px 14px 12px;font-size:13px;line-height:1.35;color:rgba(255,255,255,.86);background:linear-gradient(transparent,rgba(0,0,0,.8))}.sh b{display:block;font:700 19px/1.3 var(--num);color:#fff}
.rail{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:12px;margin-top:clamp(44px,5.4vw,72px)}
.rs{display:flex;flex-direction:column;gap:12px;padding:18px 16px 16px;border-radius:18px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line);transition:background .2s,box-shadow .2s}
.rs:hover{background:var(--p2);box-shadow:inset 0 0 0 1px rgba(63,230,210,.5)}.rs svg{color:var(--c2)}.rs b{font-size:16px;line-height:1.3}.rs small{font:600 14px/1 var(--num);color:var(--mute)}
/* 主推 */
.spot{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);border-radius:28px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line);overflow:hidden}
.im{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);grid-template-rows:repeat(2,minmax(0,1fr));gap:10px;padding:14px}
.im img{width:100%;height:100%;aspect-ratio:1;object-fit:cover;border-radius:16px}.im img:first-child{grid-row:1/3}
.tx{display:flex;flex-direction:column;gap:18px;padding:clamp(24px,3vw,40px) clamp(22px,3vw,40px) clamp(24px,3vw,36px) clamp(10px,1.4vw,22px)}
.kick{font-size:14px;font-weight:600;color:var(--c2)}.spot h3{font-size:clamp(22px,2.2vw,30px);line-height:1.3;font-weight:800;letter-spacing:-.02em}
.me{align-self:flex-end;max-width:94%;padding:13px 18px;border-radius:18px 18px 4px 18px;background:rgba(63,230,210,.12);box-shadow:inset 0 0 0 1px rgba(63,230,210,.28);font-size:15px;line-height:1.65}
.ai{font-size:15px;line-height:1.7;color:var(--sub)}.ai b{display:block;margin-bottom:4px;color:var(--ink)}
.nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:auto;padding-top:20px;border-top:1px solid var(--line)}
.nums b{display:block;width:fit-content;font:700 32px/1.1 var(--num)}.nums span{display:block;margin-top:4px;font-size:13px;line-height:1.4;color:var(--sub)}
.tx .btn{align-self:flex-start}
/* 卡片 */
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.cd{display:flex;flex-direction:column;border-radius:22px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line);overflow:hidden;transition:transform .25s,background .25s}.cd:hover{transform:translateY(-4px);background:var(--p2)}
.cv{aspect-ratio:16/10;overflow:hidden;margin:1px 1px 0;border-radius:21px 21px 0 0}.cv img{width:100%;height:100%;object-fit:cover}
.cv.n{display:flex;flex-direction:column;justify-content:space-between;padding:22px 24px 18px;background:radial-gradient(380px 220px at 100% 0,rgba(86,185,255,.2),transparent 70%),radial-gradient(320px 220px at 0 100%,rgba(141,255,192,.13),transparent 70%)}
.cv.n strong{width:fit-content;font:700 clamp(40px,4.2vw,60px)/1 var(--num);letter-spacing:-.02em}
.cv.n ul{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;color:var(--sub)}.cv.n em{margin-right:5px;font:600 14px var(--num);color:var(--ink)}
.cd .t{padding:18px 22px 22px}.cd h3{font-size:17px;line-height:1.5;font-weight:700}.cd small{display:block;margin-top:8px;font-size:14px;color:var(--mute)}
.ppl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.pp{display:flex;flex-direction:column;gap:18px;padding:22px;border-radius:22px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line)}.pp p{font-size:15px;line-height:1.75;color:#d3e0db}
.pp footer{display:flex;align-items:center;gap:12px;margin-top:auto;font-size:14px;line-height:1.35;color:var(--sub)}.pp img{width:48px;height:48px;border-radius:50%;object-fit:cover}.pp b{display:block;font-size:16px;color:var(--ink)}
.end{margin-block:clamp(64px,8vw,112px) 64px;padding:clamp(44px,6vw,76px) 24px;border-radius:32px;text-align:center;background:radial-gradient(520px 300px at 18% 0,rgba(141,255,192,.22),transparent 70%),radial-gradient(620px 340px at 86% 100%,rgba(86,185,255,.26),transparent 70%),var(--p1);box-shadow:inset 0 0 0 1px var(--line)}
.end p{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin-top:28px}
/* 案例页 */
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(28px,4vw,68px);align-items:center;padding-block:32px 60px}
.crumb{font-size:14px;color:var(--mute)}.top h1{margin-top:14px;font-size:clamp(30px,3.9vw,52px);line-height:1.2}.lead{margin-top:18px;font-size:17px;color:var(--sub)}.acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.stage{position:relative}.stage::before{content:"";position:absolute;inset:-9% -7%;background:radial-gradient(closest-side,rgba(63,230,210,.3),transparent)}
.big{position:relative;width:100%;aspect-ratio:1;object-fit:cover;border-radius:28px;box-shadow:0 0 0 1px rgba(255,255,255,.14),0 44px 80px -34px #000}
.strip{position:relative;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:12px}
.strip button{border-radius:12px;overflow:hidden;opacity:.5;transition:opacity .2s}.strip img{width:100%;aspect-ratio:1;object-fit:cover}.strip button:hover{opacity:.85}
.strip [aria-current=true]{opacity:1;outline:2px solid var(--c2);outline-offset:2px}
.numbar{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-block:1px solid var(--line)}
.numbar div{padding:26px 12px 24px 28px;border-left:1px solid var(--line);font-size:14px;color:var(--sub)}.numbar div:first-child{padding-left:0;border-left:0}
.numbar b{display:block;width:fit-content;font:700 clamp(34px,3.6vw,48px)/1.1 var(--num)}
.flow{max-width:900px;margin:auto}
.tl{position:relative;display:grid;grid-template-columns:44px minmax(0,1fr);gap:22px;padding-bottom:28px}
.tl::before{content:"";position:absolute;left:21px;top:52px;bottom:4px;width:2px;border-radius:2px;background:linear-gradient(rgba(63,230,210,.7),rgba(63,230,210,.08))}.tl:last-child::before{display:none}
.tl>i{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--p2);box-shadow:inset 0 0 0 1.5px var(--c2);font:700 17px var(--num);color:var(--c1)}
.tc{padding:24px 26px;border-radius:22px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line)}
.q{font-size:17px;font-weight:600;line-height:1.65}.a{margin-top:16px;padding-top:16px;border-top:1px solid var(--line);font-size:15px;line-height:1.8;color:var(--sub)}
.tc>img{width:100%;margin-top:18px;border-radius:14px;aspect-ratio:3/2;object-fit:cover}
.tbl{margin-top:16px}table{font-size:14px}th{padding:8px 14px 8px 0;border-bottom:1px solid rgba(255,255,255,.16);font-weight:600;color:var(--sub)}td{padding:9px 14px 9px 0;border-bottom:1px solid rgba(255,255,255,.06);color:#d3e0db}
.pr{display:flex;align-items:center;gap:18px;padding:18px 18px 18px 24px;border-radius:18px;background:var(--p1);box-shadow:inset 0 0 0 1px var(--line)}.pr+.pr{margin-top:12px}
.pr p{flex:1;font-size:15px;line-height:1.8}.pr mark{padding:2px 8px;border-radius:8px;background:rgba(63,230,210,.14);color:var(--c1);font-weight:600}.pr .btn{height:38px;padding:0 16px;font-size:14px}
.ft{display:flex;align-items:center;gap:26px;padding-block:28px 40px;font-size:14px;color:var(--mute)}.ft .brand{margin-right:auto}
@media(max-width:960px){.spot,.top{grid-template-columns:minmax(0,1fr)}.tx{padding:8px 22px 26px}.cards,.ppl{grid-template-columns:repeat(2,minmax(0,1fr))}.nav>a:not([class]){display:none}
  .rail{display:flex;overflow-x:auto;scrollbar-width:none;margin-inline:calc(-1*max(20px,3.5vw));padding-inline:max(20px,3.5vw)}.rs{flex:none;width:132px}}
@media(max-width:600px){.cards,.ppl{grid-template-columns:minmax(0,1fr)}.nums{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 10px}.numbar{grid-template-columns:repeat(2,minmax(0,1fr))}
  .numbar div{padding:20px 8px 18px 18px}.numbar div:nth-child(odd){padding-left:0;border-left:0}.numbar div:nth-child(n+3){border-top:1px solid var(--line)}
  .tl{grid-template-columns:32px minmax(0,1fr);gap:12px}.tl>i{width:32px;height:32px;font-size:14px}.tl::before{left:15px;top:38px}.tc{padding:18px}.pr{flex-direction:column;align-items:flex-start;padding:18px}
  .ask{padding-left:18px}.ask input{font-size:15px}.strip{gap:6px}.ft a:not(.brand){display:none}}
"""

NAV = (f'<nav class="nav w">{LOGO.format("e-home.html", "logo-white.svg")}<a href="#">实践指南</a><a href="e-case.html">用户案例</a><a href="#">新手入门</a>'
       f'<a class="btn dl" href="#">免费下载</a></nav>')
FOOT = f'<footer class="ft w">{LOGO.format("e-home.html", "logo-white.svg")}<a href="#">帮助中心</a><a href="#">智能体市场</a><a href="#">价格</a></footer>'


def card(k, i=None):
    c = C[k]
    if i is None:
        rows = ROWS.get(k) or [(m["value"], m["label"]) for m in c["metrics"][1:3]]
        cv = f'<div class="cv n"><strong class="gt">{e(BIG[k][0])}</strong><ul>{"".join(f"<li><em>{e(a)}</em>{e(b)}</li>" for a, b in rows)}</ul></div>'
    else:
        cv = f'<div class="cv">{pic(c, i)}</div>'
    return f'<a class="cd" href="e-case.html">{cv}<div class="t"><h3>{e(c["title"])}</h3><small>{meta(c)}</small></div></a>'


def build():
    sh = lambda k, i: f'<a class="sh" href="e-case.html">{pic(C[k], i, 480)}<span><b>{e(BIG[k][0])}</b>{e(BIG[k][1])}</span></a>'
    ra = [("FRIDGE", 0), ("STONE", 5), ("RIBBON", 0), ("AUTO", 1), ("LAMP", 1), ("PATCH", 4), ("RING", 0), ("TOILET", 3)]
    rb = [("CURTAIN", 1), ("PET", 0), ("HAT", 2), ("SOFA", 2), ("GIFT", 1), ("FAUCET", 0), ("WIG", 2), ("DESK", 4)]
    row = lambda xs: "".join(sh(k, i) for k, i in xs) * 2
    f = FRIDGE
    nums = "".join(f'<div><b class="gt">{e(m["value"])}</b><span>{e(m["label"])}</span></div>' for m in f["metrics"])
    out("e-home.html", "示例戊 首页", CSS, f"""<div class="sky">{NAV}
<section class="hero w"><p class="pill"><b>{N_ALL}</b>个案例，{N_ZH} 篇有中文全文</p><h1>看同行怎么用 Accio Work<br><span class="gt">把生意做成</span></h1>
<form class="ask" onsubmit="return false"><input placeholder="你想做什么？比如：给产品做一套主图" aria-label="搜案例"><button aria-label="搜索">{I("up")}</button></form></section>
<div class="reel"><div class="row">{row(ra)}</div><div class="row b">{row(rb)}</div></div></div>
<main class="w"><div class="rail">{"".join(f'<a class="rs" href="#">{I(s["icon"], 22)}<b>{s["short"]}</b><small>{ST_N[s["id"]]:,}</small></a>' for s in STAGES)}</div>
<section class="sec"><div class="spot"><div class="im">{pic(f, 0)}{pic(f, 1, 480)}{pic(f, 5, 480)}</div>
<div class="tx"><p class="kick">{meta(f)}</p><h3>{e(f["title"])}</h3><p class="me">{e(f["steps"][0]["prompt"])}</p><p class="ai"><b>Accio Work</b>{e(f["steps"][0]["result"])}</p>
<div class="nums">{nums}</div><a class="btn g" href="e-case.html">看完整过程 {I("go", 18)}</a></div></div></section>
<section class="sec"><div class="hd"><h2>各个环节，都有人做成了</h2><a class="more" href="#">全部案例 {I("go", 16)}</a></div>
<div class="cards">{card("STONE", 5)}{card("INQ")}{card("LAMP", 1)}{card("ADS")}{card("AUTO", 0)}{card("RIBBON", 3)}</div></section>
<section class="sec"><div class="hd"><h2>用它赚到钱的真实生意人</h2></div>
<div class="ppl">{"".join(f'<a class="pp" href="#"><p>{e(p["text"])}</p><footer>{face(p["name"])}<span><b>{p["name"]}</b>{e(p["role"])}</span></footer></a>' for p in PEOPLE)}</div></section>
<section class="end"><h2>第一次用？半小时跑通第一个任务</h2><p><a class="btn g" href="#">免费下载</a><a class="btn o" href="#">看新手入门</a></p></section></main>{FOOT}""")

    steps = ""
    for i, s in enumerate(f["steps"]):
        im = "".join(pic(f, k, 960) for k in SHOTS.get(i, []))
        steps += f'<li class="tl"><i>{i + 1}</i><div class="tc"><p class="q">{e(s["prompt"])}</p><p class="a">{e(s["result"])}</p>{im or tbl(s.get("table"))}</div></li>'
    strip = "".join(f'<button data-full="{e(src(f, i, 960))}" aria-label="看第 {i + 1} 张" aria-current="{"true" if i == 0 else "false"}">{pic(f, i, 480)}</button>' for i in range(len(f["images"])))
    out("e-case.html", "示例戊 案例详情", CSS, f"""<div class="sky">{NAV}
<header class="top w"><div><p class="crumb">用户案例 / {SHORT[f["stage"]]}</p><h1>{e(f["title"])}</h1><p class="lead">{e(f["summary"])}</p>
<p class="acts"><a class="btn g" href="#">在 Accio Work 里照着做</a><a class="btn o" href="#">英文原文</a></p></div>
<div class="stage">{pic(f, 0, 960, "big")}<div class="strip">{strip}</div></div></header></div>
<main class="w"><div class="numbar">{nums}</div>
<section class="sec"><div class="flow"><div class="hd"><h2>一步一步做出来</h2></div><ol>{steps}</ol></div></section>
<section class="sec"><div class="flow"><div class="hd"><h2>换成你的产品</h2></div>{"".join(f'<div class="pr"><p>{mark(r["prompt"])}</p><button class="btn o" data-copy="{e(r["prompt"])}">复制</button></div>' for r in f["replay"])}</div></section>
<section class="sec"><div class="hd"><h2>接着看</h2><a class="more" href="#">全部案例 {I("go", 16)}</a></div><div class="cards">{card("STONE", 5)}{card("RIBBON", 3)}{card("AUTO", 0)}</div></section>
<div style="height:90px"></div></main>{FOOT}""",
        "var big=document.querySelector('.big'),bs=document.querySelectorAll('.strip button');bs.forEach(function(b){b.addEventListener('click',function(){big.src=b.dataset.full;"
        "bs.forEach(function(x){x.setAttribute('aria-current',x===b)})})})")
