"""首页：真实对话演示 → 图片墙 → 精选案例 → 商家故事 → 新手入门。"""
from ..content import BY_SLUG, CASES, GUIDE_BY_STAGE, ROLES, SITE, STAGE_ORDER, STAGES, TOTAL, stage_total
from ..ui import e, figure, icon, img, link, num, page, say, script, table


def demo():
    """按环节切换，每个环节放一段真实案例里的对话。放哪一步由 site.json 的 demo 决定（step、images 从 1 数）。"""
    first = SITE.get("demo_first", STAGE_ORDER[0])
    tabs = panels = ""
    for st in STAGE_ORDER:
        d = SITE["demo"][st]
        c, s = BY_SLUG[d["slug"]], STAGES[st]
        step = c["steps"][d["step"] - 1]
        pics = [c["images"][i - 1] for i in d.get("images", [])]
        show = f'<div class="pics">{"".join(figure(i, lazy=st != first) for i in pics)}</div>' if pics else table(step.get("table"))
        on = st == first
        tabs += (f'<button type="button" role="tab" id="t-{st}" aria-controls="d-{st}" aria-selected="{"true" if on else "false"}"'
                 f'{"" if on else " tabindex=-1"}><b>{e(s["short"])}</b><span>{num(stage_total(st))}</span></button>')
        guide = link(f"guides/{st}.html", f"{e(s['short'])}指南", "go") if st in GUIDE_BY_STAGE else ""
        panels += (f'<div class="talk" role="tabpanel" id="d-{st}" aria-labelledby="t-{st}"{"" if on else " hidden"}>'
                   f'{say(step["prompt"])}<div class="reply"><p>{e(step["result"])}</p>{show}</div>'
                   f'<p class="talk-f">{link(f"cases/{c["slug"]}.html", "看这个案例的完整过程" + icon("arrow"), "go")}{guide}'
                   f'{link(f"cases/index.html?stage={st}", f"全部 {num(stage_total(st))} 个{e(s["short"])}案例", "go")}</p></div>')
    return f'<div class="demo" id="demo"><div class="tabs" role="tablist" aria-label="业务环节">{tabs}</div>{panels}</div>'


def wall():
    out = ""
    for s in SITE["wall"]:
        c = BY_SLUG[s]
        out += f'<a href="cases/{e(s)}.html">{img(c["images"][0]["src"], c["title"])}<span>{e(c["title"])}</span></a>'
    return out


def results():
    out = ""
    for s in SITE["featured"]:
        c = BY_SLUG[s]
        m = c["metrics"][SITE.get("featured_metric", {}).get(s, 1) - 1]  # 默认放第一个数字，可在 site.json 里换
        v, l = m["value"], m["label"]
        out += (f'<a href="cases/{e(s)}.html"><p class="big">{e(v)}<span>{e(l)}</span></p><div><h3>{e(c["title"])}</h3>'
                f'<p>{e(c["summary"])}</p></div>{icon("arrow")}</a>')
    return out


def build():
    title = "<br>".join(e(x) for x in SITE["hero_title"].split("\n"))
    roles = "".join(link(f"cases/index.html?role={e(r)}", e(r)) for r in ROLES if any(c["role"] == r for c in CASES))
    stories = "".join(f'<a href="cases/index.html?stage={e(s["stage"])}"><p>{e(s["text"])}</p><b>{e(s["name"])}</b><span>{e(s["role"])}</span></a>'
                      for s in SITE["stories"])
    start = "".join(f"<li>{e(x['title'])}</li>" for x in SITE["start"]["sections"])
    body = f"""
<section class="hero"><div class="wrap">
  <div class="hero-t">
    <h1>{title}</h1>
    <div>
      <form class="search" action="cases/index.html" role="search">
        <input id="home-q" name="q" type="search" placeholder="搜案例：询盘、直通车、主图" aria-label="搜索案例">
        <button type="submit" aria-label="搜索">{icon('search')}</button>
      </form>
      <p class="roles">{roles}</p>
    </div>
  </div>
  {demo()}
</div></section>

<section class="sec"><div class="wrap">
  <div class="sec-h"><h2>这些图都是案例里做出来的</h2>{link('cases/index.html?stage=visual', '全部图片视频案例' + icon('arrow'), 'go')}</div>
  <div class="wall">{wall()}</div>
</div></section>

<section class="sec results-s"><div class="wrap">
  <div class="sec-h"><h2>先看结果，再看怎么做到的</h2>{link('cases/index.html', f'全部 {num(TOTAL)} 个案例' + icon('arrow'), 'go')}</div>
  <div class="results">{results()}</div>
</div></section>

<section class="sec deep"><div class="wrap">
  <h2>他们用 Accio Work 做成了生意</h2>
  <div class="stories">{stories}</div>
</div></section>

<section class="sec begin"><div class="wrap">
  <div><h2>第一次用，四步跑通</h2><p class="acts">{link('start.html', '看新手入门', 'btn')}{link(SITE['download_url'], '免费下载', 'btn line', True)}</p></div>
  <ol class="num">{start}</ol>
</div></section>
"""
    return {"index.html": page(f"{SITE['name']}｜{SITE['tagline']}", body, "", "home", scripts=script("", "home"))}
