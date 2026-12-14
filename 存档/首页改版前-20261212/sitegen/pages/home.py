"""首页：搜索 + 按环节切换的真实对话 → 精选案例 → 指南 → 商家故事 → 新手入门。"""
from ..content import BY_SLUG, GUIDES, SITE, STAGE_ORDER, STAGES, TOTAL, stage_total
from .hub import home_tiles
from ..ui import card, e, icon, img, link, num, page, script, table, talk


def demo():
    """按环节切换，每个环节放一段真实案例里的对话。放哪一步由 site.json 的 demo 决定（step、images 从 1 数）。
    右边放这个案例做出来的图；没写 images 就放这一步的表格。"""
    first = SITE.get("demo_first", STAGE_ORDER[0])
    tabs = panels = ""
    for st in STAGE_ORDER:
        d = SITE["demo"][st]
        c, s, on = BY_SLUG[d["slug"]], STAGES[st], st == first
        step = c["steps"][d["step"] - 1]
        pics = [c["images"][i - 1] for i in d.get("images", [])]
        if pics:
            side = f'<div class="shots">{"".join(img(i["src"], i.get("alt", ""), lazy=not on) for i in pics)}</div>'
        else:
            t = step.get("table") or {}
            side = f'<div class="shots data">{table({**t, "rows": (t.get("rows") or [])[:6]})}</div>'
        facts = "".join(f'<li><i></i><span><b>{e(m["value"])}</b> {e(m["label"])}</span></li>' for m in c["metrics"][:2])
        tabs += (f'<button type="button" role="tab" id="t-{st}" aria-controls="d-{st}" aria-selected="{"true" if on else "false"}"'
                 f'{"" if on else " tabindex=-1"}>{e(s["short"])}</button>')
        panels += (f'<div class="app" role="tabpanel" id="d-{st}" aria-labelledby="t-{st}"{"" if on else " hidden"}>'
                   f'<div class="chat">{talk(step)}<ul class="facts">{facts}</ul>'
                   f'<p class="app-f">{link(f"cases/{c["slug"]}.html", "看完整过程" + icon("arrow"), "btn")}'
                   f'{link(f"cases/index.html?stage={st}", f"全部 {num(stage_total(st))} 个{e(s["short"])}案例", "go")}</p></div>{side}</div>')
    return f'<div class="demo" id="demo"><div class="tabs" role="tablist" aria-label="业务环节">{tabs}</div><div class="stage">{panels}</div></div>'


def featured():
    pick = lambda k, s: SITE.get(k, {}).get(s, 1)
    return "".join(card(BY_SLUG[s], "", pick("featured_metric", s), pick("featured_image", s)) for s in SITE["featured"])


def people():
    """只放有头像的商家故事（site.json 的 stories 里带 face 的）。"""
    out = ""
    for s in SITE["stories"]:
        if s.get("face"):
            face = f'<img src="{e(s["face"])}_400x400q80.jpg_.webp" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
            out += (f'<a class="pp" href="cases/index.html?stage={e(s["stage"])}"><p>{e(s["text"])}</p>'
                    f'<footer>{face}<span><b>{e(s["name"])}</b>{e(s["role"])}</span></footer></a>')
    return out


def build():
    title = "<br>".join(e(x) for x in SITE["hero_title"].split("\n"))
    guides = "".join(link(f'guides/{g["stage"]}.html', f'<span>{e(STAGES[g["stage"]]["short"])}</span><b>{e(g["title"])}</b>{icon("arrow")}', "next") for g in GUIDES)
    body = f"""
<section class="hero w">
  <h1>{title}</h1>
  <form class="ask" action="cases/index.html" role="search">
    <input name="q" type="search" placeholder="你想做什么？比如：给产品做一套主图" aria-label="搜索案例">
    <button type="submit" aria-label="搜索">{icon('up')}</button>
  </form>
  {demo()}
</section>

<section class="sec w">
  <h2>今天值得看的案例</h2>
  <div class="cards four trim6">{featured()}</div>
  <p class="more">{link('cases/index.html', f'全部 {num(TOTAL)} 个案例' + icon('arrow'), 'btn lite')}</p>
</section>

<section class="sec w">
  <h2>手上的事，照着指南做</h2>
  <div class="tiles">{guides}</div>
</section>

<section class="sec w">
  <h2>还能在这里找到</h2>
  <div class="hub">{home_tiles()}</div>
</section>

<section class="sec w">
  <h2>用它赚到钱的真实生意人</h2>
  <div class="ppl">{people()}</div>
</section>

<section class="end w" style="max-width:1104px">
  <h2>第一次用？半小时跑通第一个任务</h2>
  <p class="acts">{link(SITE['download_url'], '免费下载', 'btn', True)}{link('start.html', '看新手入门', 'btn lite')}</p>
</section>
"""
    return {"index.html": page(f"{SITE['name']}｜{SITE['tagline']}", body, "", "home", scripts=script("", "home"))}
