"""实践指南：列表页和 7 篇正文。"""
from ..content import BY_SLUG, CASES, GUIDES, SITE, STAGES
from ..ui import Sections, card, e, icon, link, page, prompt, ul


def index():
    items = ""
    for g in GUIDES:
        names = "".join(f"<li>{e(s['title'])}</li>" for s in g.get("steps") or [])
        items += (f'<a href="{g["stage"]}.html"><div><span>{e(STAGES[g["stage"]]["name"])}</span><h2>{e(g["title"])}</h2><p>{e(g.get("summary"))}</p></div>'
                  f'<ol class="num">{names}</ol></a>')
    body = f"""
<section class="doc-h"><div class="wrap"><h1>实践指南</h1>
  <p class="lead">按国际站商家的日常工作分成 {len(GUIDES)} 篇，每篇讲清准备什么、分几步、每步对 Accio Work 说什么。</p></div></section>
<div class="wrap glist">{items}</div>
"""
    return page(f"实践指南｜{SITE['name']}", body, "../", "guides")


def build_one(g):
    st = STAGES[g["stage"]]
    s = Sections()
    s.add("who", "适合谁", ul(g.get("for_who")))
    s.add("prep", "开始前准备", ul(g.get("prepare")))
    li, sub = "", []
    for i, x in enumerate(g.get("steps") or [], 1):
        sub.append((f"s{i}", x.get("title")))
        tip = f'<p class="tip">{e(x["tip"])}</p>' if x.get("tip") else ""
        li += f'<li id="s{i}"><h3>{e(x.get("title"))}</h3><p>{e(x.get("what"))}</p>{prompt(x["prompt"]) if x.get("prompt") else ""}{tip}</li>'
    s.add("steps", "操作步骤", f'<ol class="how">{li}</ol>', sub)
    s.add("pit", "容易踩的坑", ul(g.get("pitfalls"), "pit"))

    rel = [BY_SLUG[x] for x in g.get("related_cases") or [] if x in BY_SLUG]
    if len(rel) < 3:
        rel += [c for c in CASES if c["stage"] == g["stage"] and c not in rel][:6 - len(rel)]
    nxt = GUIDES[(GUIDES.index(g) + 1) % len(GUIDES)]
    after = link(f'{nxt["stage"]}.html', f'<span>下一篇</span><b>{e(nxt["title"])}</b>{icon("arrow")}', "next") if nxt is not g else ""
    body = f"""
<article>
  <header class="doc-h"><div class="wrap">
    <nav class="crumb" aria-label="位置">{link('index.html', '实践指南')}{link(f'../cases/index.html?stage={g["stage"]}', e(st['short']) + '案例')}</nav>
    <h1>{e(g['title'])}</h1>
    <p class="lead">{e(g.get('summary'))}</p>
  </div></header>
  <div class="wrap doc">{s.toc()}<div class="doc-b">{s.body()}{after}</div></div>
</article>
<section class="sec more-s" id="rel"><div class="wrap">
  <div class="sec-h"><h2>看看别人怎么做的</h2>{link(f'../cases/index.html?stage={g["stage"]}', f'全部{e(st["short"])}案例' + icon('arrow'), 'go')}</div>
  <div class="grid">{''.join(card(c, '../') for c in rel[:6])}</div>
</div></section>
"""
    return page(f"{g['title']}｜{SITE['name']}", body, "../", "guides", g.get("summary", ""))


def build():
    return {"guides/index.html": index(), **{f"guides/{g['stage']}.html": build_one(g) for g in GUIDES}}
