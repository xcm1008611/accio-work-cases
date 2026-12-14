"""实践指南：列表页和 7 篇正文。"""
from ..content import BY_SLUG, CASES, GUIDES, SITE, STAGES
from ..ui import box, card, e, icon, link, page, prompt, section, ul


def index():
    items = ""
    for g in GUIDES:
        names = "".join(f"<li>{e(s['title'])}</li>" for s in g.get("steps") or [])
        items += (f'<a class="box" href="{g["stage"]}.html"><div><span>{e(STAGES[g["stage"]]["name"])}</span><h2>{e(g["title"])}</h2><p>{e(g.get("summary"))}</p></div>'
                  f'<ol class="num">{names}</ol></a>')
    body = f"""
<header class="head solo w"><div><h1>实践指南</h1>
  <p class="lead">按国际站商家的日常工作分成 {len(GUIDES)} 篇，每篇讲清准备什么、分几步、每步对 Accio Work 说什么。</p></div></header>
<div class="w"><div class="gl">{items}</div></div>
"""
    return page(f"实践指南｜{SITE['name']}", body, "../", "guides")


def build_one(g):
    st = STAGES[g["stage"]]
    li = ""
    for x in g.get("steps") or []:
        tip = f'<p class="tip">{e(x["tip"])}</p>' if x.get("tip") else ""
        li += f'<li class="box"><h3>{e(x.get("title"))}</h3><p>{e(x.get("what"))}</p>{prompt(x["prompt"]) if x.get("prompt") else ""}{tip}</li>'
    who = box(f'<h3>适合谁</h3>{ul(g.get("for_who"))}') if g.get("for_who") else ""
    prep = box(f'<h3>开始前准备</h3>{ul(g.get("prepare"))}') if g.get("prepare") else ""

    rel = [BY_SLUG[x] for x in g.get("related_cases") or [] if x in BY_SLUG]
    if len(rel) < 3:
        rel += [c for c in CASES if c["stage"] == g["stage"] and c not in rel][:6 - len(rel)]
    nxt = GUIDES[(GUIDES.index(g) + 1) % len(GUIDES)]
    after = link(f'{nxt["stage"]}.html', f'<span>下一篇</span><b>{e(nxt["title"])}</b>{icon("arrow")}', "next") if nxt is not g else ""
    body = f"""
<article>
  <header class="head solo w"><div>
    <nav class="crumb" aria-label="位置">{link('index.html', '实践指南')}{link(f'../cases/index.html?stage={g["stage"]}', e(st['short']) + '案例')}</nav>
    <h1>{e(g['title'])}</h1>
    <p class="lead">{e(g.get('summary'))}</p>
  </div></header>
  <div class="w"><div class="body">
    {f'<div class="two">{who}{prep}</div>' if who or prep else ''}
    {section('steps', '操作步骤', f'<ol class="how">{li}</ol>' if li else '')}
    {section('pit', '容易踩的坑', box(ul(g.get('pitfalls'), 'pit')))}
    {after}
  </div></div>
</article>
<section class="sec w" id="rel">
  <h2>看看别人怎么做的</h2>
  <div class="cards">{''.join(card(c, '../') for c in rel[:6])}</div>
  <p class="more">{link(f'../cases/index.html?stage={g["stage"]}', f'全部{e(st["short"])}案例' + icon('arrow'), 'btn lite')}</p>
</section>
"""
    return page(f"{g['title']}｜{SITE['name']}", body, "../", "guides", g.get("summary", ""))


def build():
    return {"guides/index.html": index(), **{f"guides/{g['stage']}.html": build_one(g) for g in GUIDES}}
