"""己：便当格。浅灰底上大小不一的圆角格子，一格只讲一件事。"""
from .common import *

CSS = """
:root{ /* 便当格：浅灰底、白格子、大圆角；只有三种淡彩色和一格深色，字用最重的黑体 */
  --bg:#f1f2f4;--ink:#101316;--sub:#626970;--mute:#9aa1a8;--line:#e3e5e9;--mint:#c6f5de;--aqua:#bcf0f2;--blue:#d6e7ff;--dark:#0f1513;--g:#0a9166;--r:28px}
body{color:var(--ink);background:var(--bg)}
.w{max-width:1280px;margin:auto;padding-inline:max(16px,3vw)}
.nav{position:sticky;top:12px;z-index:9;display:flex;align-items:center;gap:4px;width:fit-content;max-width:calc(100% - 32px);margin:12px auto 0;padding:7px 7px 7px 22px;border-radius:99px;background:rgba(255,255,255,.88);-webkit-backdrop-filter:saturate(1.6) blur(14px);backdrop-filter:saturate(1.6) blur(14px);box-shadow:0 0 0 1px rgba(16,19,22,.06),0 16px 32px -20px rgba(16,19,22,.4)}
.nav .brand{margin-right:14px}.l{padding:7px 14px;border-radius:99px;font-size:15px;color:var(--sub);white-space:nowrap}.l:hover{background:var(--bg);color:var(--ink)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:44px;padding:0 22px;border-radius:99px;background:var(--ink);color:#fff;font-weight:600;font-size:15px;white-space:nowrap}
.btn.lite{background:#fff;color:var(--ink)}.nav .btn{height:40px;margin-left:8px}
.hero{padding-block:clamp(36px,5vw,68px) clamp(24px,3vw,40px)}
h1{font-size:clamp(34px,5.4vw,72px);line-height:1.12;font-weight:800;letter-spacing:-.04em}h1 span{color:var(--mute)}
.grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-auto-rows:minmax(158px,auto);gap:18px}
.t{position:relative;display:flex;flex-direction:column;padding:26px;border-radius:var(--r);background:#fff;overflow:hidden}
a.t{transition:transform .25s,box-shadow .25s}a.t:hover{transform:translateY(-3px);box-shadow:0 26px 44px -30px rgba(16,19,22,.5)}
.chip{align-self:flex-start;padding:3px 12px;border-radius:99px;background:var(--bg);font-size:13px;font-weight:600;color:var(--sub)}
.go{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--ink);color:#fff;flex:none}
/* 主推 */
.t.feat,.t.shot,.t.photo{padding:0}.feat{grid-column:span 7;grid-row:span 3;min-height:440px;color:#fff}
.feat>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.feat::after{content:"";position:absolute;inset:0;background:linear-gradient(rgba(6,10,9,.72),rgba(6,10,9,0) 44%,rgba(6,10,9,0) 58%,rgba(6,10,9,.55))}
.feat .top,.feat .bot{position:relative;z-index:1;padding:28px 30px}.feat .chip{background:rgba(255,255,255,.2);color:#fff;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.feat h2{max-width:14em;margin-top:14px;font-size:clamp(24px,2.7vw,36px);line-height:1.25;font-weight:800;letter-spacing:-.025em}
.feat .bot{display:flex;align-items:flex-end;gap:16px;margin-top:auto}.feat .go{margin-left:auto;width:52px;height:52px;background:#fff;color:var(--ink)}
.say{max-width:440px;padding:13px 18px;border-radius:20px 20px 20px 6px;background:rgba(255,255,255,.93);font-size:15px;line-height:1.6;color:var(--ink)}
/* 数量和搜索 */
.count{grid-column:span 5;grid-row:span 2;gap:18px;background:var(--dark);color:#fff}
.count .n{display:flex;align-items:baseline;gap:10px;font-size:20px;font-weight:600;color:rgba(255,255,255,.66)}.count .n b{font:700 clamp(60px,6.6vw,96px)/.95 var(--num);letter-spacing:-.02em;color:#fff}
.ask{display:flex;align-items:center;gap:10px;height:52px;padding:0 6px 0 18px;border-radius:16px;background:rgba(255,255,255,.1)}.ask input{flex:1;font-size:16px}.ask input::placeholder{color:rgba(255,255,255,.5)}
.ask button{display:grid;place-items:center;width:40px;height:40px;border-radius:12px;background:linear-gradient(140deg,#8dffc0,#3fe6d2);color:#06100e;flex:none}
.stg{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}.stg a{padding:5px 14px;border-radius:99px;background:rgba(255,255,255,.1);font-size:14px;color:rgba(255,255,255,.88)}.stg a:hover{background:rgba(255,255,255,.2)}
/* 数字格 */
.num{justify-content:space-between;gap:10px;padding:22px 24px}.num b{font:700 clamp(36px,3.6vw,52px)/1 var(--num);letter-spacing:-.01em}.num span{font-size:15px;font-weight:600;color:rgba(16,19,22,.72)}
.num svg{position:absolute;right:20px;top:20px;opacity:.5}.mint{background:linear-gradient(140deg,#cdf7e3,#aeeed5)}.blue{background:linear-gradient(140deg,#deebff,#c3dbff)}.aqua{background:linear-gradient(140deg,#c9f3f4,#aee9ee)}
.s3{grid-column:span 3}.s2{grid-column:span 2}.s4{grid-column:span 4}.s8{grid-column:span 8}.r2{grid-row:span 2}
/* 图格 */
.ph{position:relative;flex:1;min-height:170px}.ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.cap{padding:18px 24px 22px}.cap h3{font-size:17px;line-height:1.45;font-weight:700}.cap small{display:block;margin-top:6px;font-size:14px;color:var(--mute)}
/* 对话格 */
.chat{gap:12px}.me{align-self:flex-end;max-width:92%;padding:12px 16px;border-radius:18px 18px 6px 18px;background:var(--mint);font-size:15px;font-weight:500;line-height:1.6}
.ai{font-size:15px;line-height:1.7;color:#2e353b}.kv{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:auto;padding-top:14px;border-top:1px solid var(--line)}
.kv b{display:block;font:700 26px/1.1 var(--num)}.kv span{font-size:13px;color:var(--sub)}
/* 商家格 */
.story{gap:18px}.story p{font-size:17px;font-weight:500;line-height:1.7}.who{display:flex;align-items:center;gap:12px;margin-top:auto;font-size:14px;line-height:1.35;color:var(--sub)}
.who img{width:52px;height:52px;border-radius:16px;object-fit:cover}.who b{display:block;font-size:16px;color:var(--ink)}
.guide{flex-direction:row;align-items:center;gap:18px}.guide b{font:700 76px/1 var(--num)}.guide h3{font-size:19px;font-weight:700;line-height:1.35}.guide small{display:block;margin-top:4px;font-size:14px;line-height:1.5;color:rgba(16,19,22,.62)}
.cta{flex-direction:row;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:18px;padding-inline:34px;background:radial-gradient(420px 260px at 0 0,#b6f2ec,transparent 70%),radial-gradient(520px 300px at 100% 100%,#bddcff,transparent 70%),#c8f6de}
.cta h2{font-size:clamp(22px,2.4vw,30px);line-height:1.3;font-weight:800;letter-spacing:-.02em}.cta p{display:flex;flex-wrap:wrap;gap:10px}
.sh{margin:clamp(48px,6vw,80px) 4px 22px;font-size:clamp(24px,2.8vw,36px);font-weight:800;letter-spacing:-.03em}
.ft{display:flex;align-items:center;gap:26px;padding-block:44px 40px;font-size:14px;color:var(--sub)}.ft .brand{margin-right:auto}
/* 案例页 */
.c1{grid-auto-rows:auto;margin-top:clamp(24px,3vw,40px)}.title{grid-column:span 7;padding:34px 36px 36px}.photo{grid-column:span 5;grid-row:span 2;min-height:360px}.photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.crumb{font-size:14px;color:var(--mute)}.title h1{margin-top:14px;font-size:clamp(30px,3.8vw,50px);line-height:1.18;letter-spacing:-.035em}.lead{margin-top:16px;font-size:17px;color:var(--sub)}
.acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}.acts .lite{background:var(--bg)}
.stats{grid-column:span 7;flex-direction:row;padding-block:28px}.stats div{flex:1;padding-left:22px;border-left:1px solid var(--line);font-size:14px;color:var(--sub)}.stats div:first-child{padding-left:0;border-left:0}
.stats b{display:block;font:700 clamp(34px,3.6vw,48px)/1.05 var(--num);color:var(--ink)}
.step{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:18px}.step+.step{margin-top:18px}
.ask2{align-self:start;position:sticky;top:84px;gap:28px;background:var(--mint)}.step:nth-child(3n+2) .ask2{background:var(--aqua)}.step:nth-child(3n) .ask2{background:var(--blue)}
.ask2 i{font:700 60px/1 var(--num);color:rgba(16,19,22,.2)}.ask2 p{margin-top:auto;font-size:19px;font-weight:700;line-height:1.55}
.got p{font-size:16px;line-height:1.8;color:#2b3237}.got img{width:100%;margin-top:18px;border-radius:18px;aspect-ratio:3/2;object-fit:cover}
.tbl{margin-top:16px}table{font-size:14px}th{padding:8px 14px 8px 0;border-bottom:1px solid #cfd3d8;font-weight:600;color:var(--sub)}td{padding:9px 14px 9px 0;border-bottom:1px solid var(--line)}
.take{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:18px}.take .t{gap:10px;padding:24px 22px}.take h3{font-size:18px;font-weight:700;line-height:1.4}.take p{font-size:14px;line-height:1.7;color:var(--sub)}
.reps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.rep{gap:18px}.rep p{font-size:16px;line-height:1.75}.rep mark{padding:2px 8px;border-radius:8px;background:var(--mint);font-weight:600}
.rep button{align-self:flex-start;height:38px;margin-top:auto;padding:0 18px;border-radius:99px;background:var(--bg);font-size:14px;font-weight:600}.rep button:hover{background:#e4e6ea}
.c1+.sh{margin-top:clamp(40px,5vw,64px)}main>.cta{margin-top:18px;min-height:150px}
@media(max-width:980px){.grid{grid-template-columns:repeat(6,minmax(0,1fr))}.feat,.count,.title,.photo,.stats,.s8,.s4{grid-column:span 6}.s3,.s2{grid-column:span 3}.take{grid-template-columns:repeat(2,minmax(0,1fr))}
  .l{display:none}.r2{grid-row:auto}.ph{min-height:0;aspect-ratio:4/3}.story{gap:22px}.photo{grid-row:auto;aspect-ratio:4/3;min-height:0}.step{grid-template-columns:minmax(0,1fr)}.ask2 p{margin-top:0}.ask2{position:static;gap:14px}.ask2 i{font-size:40px}}
@media(max-width:600px){.grid{gap:12px}.t{padding:22px;border-radius:24px}.feat{min-height:440px}.feat .top,.feat .bot{padding:22px}.say{display:none}.cap{padding:14px 16px 16px}.cap h3{font-size:15px}.reps,.take{grid-template-columns:minmax(0,1fr);gap:12px}.step,.step+.step{gap:12px;margin-top:12px}
  .stats{flex-wrap:wrap;gap:18px 0}.stats div{flex:none;width:50%}.stats div:nth-child(odd){padding-left:0;border-left:0}.title{padding:26px 22px}.cta{padding-inline:22px}.guide b{font-size:60px}.ft a:not(.brand){display:none}}
"""

NAV = (f'<nav class="nav">{LOGO.format("f-home.html", "logo.svg")}<a class="l" href="#">实践指南</a><a class="l" href="f-case.html">用户案例</a><a class="l" href="#">新手入门</a>'
       f'<a class="btn" href="#">免费下载</a></nav>')
FOOT = f'<footer class="ft w">{LOGO.format("f-home.html", "logo.svg")}<a href="#">帮助中心</a><a href="#">智能体市场</a><a href="#">价格</a></footer>'
CTA = '<div class="t cta s8"><h2>第一次用？半小时跑通第一个任务</h2><p><a class="btn" href="#">免费下载</a><a class="btn lite" href="#">看新手入门</a></p></div>'


def shot(k, i, span="s3"):
    c = C[k]
    return f'<a class="t shot {span} r2" href="f-case.html"><div class="ph">{pic(c, i)}</div><div class="cap"><h3>{e(c["title"])}</h3><small>{meta(c)}</small></div></a>'


def num(k, tone, span):
    return f'<a class="t num {tone} {span}" href="f-case.html">{I("go", 20)}<b>{e(BIG[k][0])}</b><span>{e(BIG[k][1])}</span></a>'


def build():
    f, ads, p = FRIDGE, C["ADS"], PEOPLE[0]
    st = ads["steps"][4]
    kv = [("−62%", "点击单价"), ("+210%", "曝光"), ("+158%", "点击")]          # 这一步表格里的三行
    ai = "。".join(st["result"].split("。")[:2]) + "。"
    out("f-home.html", "示例己 首页", CSS, f"""{NAV}
<main class="w"><header class="hero"><h1>看同行怎么用 Accio Work<br><span>把生意做成。</span></h1></header>
<div class="grid">
<a class="t feat" href="f-case.html">{pic(f, 0, 960)}<div class="top"><span class="chip">{meta(f)}</span><h2>{e(f["title"])}</h2></div>
<div class="bot"><p class="say">{e(f["steps"][0]["prompt"])}</p><i class="go">{I("go")}</i></div></a>
<div class="t count"><p class="n"><b>{N_ALL}</b>个案例</p>
<form class="ask" onsubmit="return false"><input placeholder="你想做什么？" aria-label="搜案例"><button aria-label="搜索">{I("up", 18)}</button></form>
<p class="stg">{"".join(f'<a href="#">{s["short"]}</a>' for s in STAGES)}</p></div>
{num("INQ", "blue", "s3")}{num("WA", "mint", "s2")}
{shot("STONE", 5, "s4")}
<a class="t chat s4 r2" href="f-case.html"><span class="chip">{meta(ads)}</span><p class="me">{e(st["prompt"])}</p><p class="ai">{e(ai)}</p>
<div class="kv">{"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in kv)}</div></a>
<a class="t story s4 r2" href="#"><p>{e(p["text"])}</p><div class="who">{face(p["name"])}<span><b>{p["name"]}</b>{e(p["role"])}</span></div></a>
<a class="t guide aqua s4" href="#"><b>{len(GUIDES)}</b><div><h3>篇实践指南</h3><small>{" · ".join(SHORT.values())}</small></div></a>
{CTA}</div>
<h2 class="sh">再看几个</h2>
<div class="grid">{shot("RIBBON", 0)}{shot("AUTO", 1)}{shot("PATCH", 4)}{shot("LAMP", 1)}</div></main>{FOOT}""")

    steps = ""
    for i, s in enumerate(f["steps"]):
        im = "".join(pic(f, k, 960) for k in SHOTS.get(i, []))
        steps += f'<li class="step"><div class="t ask2"><i>{i + 1:02d}</i><p>{e(s["prompt"])}</p></div><div class="t got"><p>{e(s["result"])}</p>{im or tbl(s.get("table"))}</div></li>'
    out("f-case.html", "示例己 案例详情", CSS, f"""{NAV}
<main class="w"><div class="grid c1"><div class="t title"><p class="crumb">用户案例 / {SHORT[f["stage"]]}</p><h1>{e(f["title"])}</h1><p class="lead">{e(f["summary"])}</p>
<p class="acts"><a class="btn" href="#">在 Accio Work 里照着做</a><a class="btn lite" href="#">英文原文</a></p></div>
<div class="t photo">{pic(f, 0, 960)}</div>
<div class="t stats">{"".join(f'<div><b>{e(m["value"])}</b>{e(m["label"])}</div>' for m in f["metrics"])}</div></div>
<h2 class="sh">一步一步</h2><ol>{steps}</ol>
<h2 class="sh">做完学到的</h2><div class="take">{"".join(f'<div class="t"><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></div>' for x in f["takeaways"])}</div>
<h2 class="sh">换成你的产品</h2><div class="reps">{"".join(f'<div class="t rep"><p>{mark(r["prompt"])}</p><button data-copy="{e(r["prompt"])}">复制</button></div>' for r in f["replay"][:4])}</div>
{CTA.replace(" s8", "")}</main>{FOOT}""")
