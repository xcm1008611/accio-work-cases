"""首页：标题、搜索、各栏目的数量 → 按环节切换的真实对话 → 精选案例和案例图墙 → 七个环节的指南
→ 课程、资讯、文档、需求市场、合作 → 商家故事 → 新手入门。"""
from ..content import BY_SLUG, CASES, GUIDES, HUB, SITE, STAGE_ORDER, STAGES, TOTAL, stage_total, take_turns
from ..ui import card, e, icon, img, link, num, page, script, size, table
from .hub import PLAY, video_count

ASKS = ["给产品做一套主图", "把 1688 的货搬到国际站", "181 条询盘自动分级回复", "查清陌生买家的底细", "直通车的钱花在哪了", "每天自动出一份店铺日报"]
DOCS = ["help-install", "help-start-task", "help-credits", "help-scheduled-tasks", "help-knowledge-base"]  # 首页上露出的几篇文档


def head(tag, title):
    return f'<div class="sh"><span class="eb">{e(tag)}</span><h2>{e(title)}</h2></div>'


def counts():
    n = HUB["news"]
    items = [("cases/index.html", TOTAL, "用户案例"), ("guides/index.html", len(GUIDES), "实践指南"), ("courses.html", video_count(), "视频课程"),
             ("docs.html", sum(len(g["items"]) for g in HUB["docs"]["groups"]), "帮助文档"), ("news.html", len(n["updates"]) + len(n["events"]), "资讯"),
             ("market.html", len(HUB["market"]["needs"]), "需求")]
    return "".join(f'<li><a href="{u}"><b data-n="{v}">{num(v)}</b>{t}</a></li>' for u, v, t in items)


SPARK = ('<svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2l2.1 6.4a2.4 2.4 0 0 0 1.5 1.5L22 12'
         'l-6.4 2.1a2.4 2.4 0 0 0-1.5 1.5L12 22l-2.1-6.4a2.4 2.4 0 0 0-1.5-1.5L2 12l6.4-2.1a2.4 2.4 0 0 0 1.5-1.5z"/></svg>')


def demo():
    """按环节切换，每个环节放一段真实案例里的对话，做成一个深色的“应用窗口”。
    放哪一步由 site.json 的 demo 决定（step、images 从 1 数）。右边放这个案例做出来的图（最多三张，叠着放）；
    没写 images 就放这一步的表格。打字、出图、数字跳动这些动效在 assets/js/home.js，没有脚本时就是静止的完整内容。"""
    first = SITE.get("demo_first", STAGE_ORDER[0])
    tabs = panels = ""
    for st in STAGE_ORDER:
        d = SITE["demo"][st]
        c, s, on = BY_SLUG[d["slug"]], STAGES[st], st == first
        step = c["steps"][d["step"] - 1]
        pics = [c["images"][i - 1] for i in d.get("images", [])][:3]
        if pics:
            shots = "".join(f'<div class="ph">{img(i["src"], i.get("alt", ""), lazy=not on, n=960 if k == 0 else 480)}</div>' for k, i in enumerate(pics))
            side = f'<div class="shots n{len(pics)}"><div class="tilt">{shots}</div></div>'
        else:
            t = step.get("table") or {}
            side = f'<div class="shots data"><div class="tilt">{table({**t, "rows": (t.get("rows") or [])[:6]})}</div></div>'
        facts = "".join(f'<li><b{f" class={size(m["value"])}" if size(m["value"]) else ""}>{e(m["value"])}</b>{e(m["label"])}</li>' for m in c["metrics"][:3])
        tabs += (f'<button type="button" role="tab" id="t-{st}" aria-controls="d-{st}" aria-selected="{"true" if on else "false"}"'
                 f'{"" if on else " tabindex=-1"}>{e(s["short"])}<i></i></button>')
        panels += (f'<div class="app" role="tabpanel" id="d-{st}" aria-labelledby="t-{st}"{"" if on else " hidden"}>'
                   f'<div class="chat"><p class="win" aria-hidden="true"><i></i><i></i><i></i><span>{e(c["title"])}</span></p>'
                   f'<p class="me"><span class="vh">你说：</span><span class="ty">{e(step.get("prompt"))}</span></p>'
                   f'<div class="ai"><b>{SPARK}Accio Work<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span></b><p>{e(step.get("result"))}</p></div>'
                   f'<ul class="facts">{facts}</ul>'
                   f'<p class="app-f">{link(f"cases/{c["slug"]}.html", "看完整过程" + icon("arrow"), "btn")}'
                   f'{link(f"cases/index.html?stage={st}", f"全部 {num(stage_total(st))} 个{e(s["short"])}案例", "go")}</p></div>{side}</div>')
    return f'<div class="demo" id="demo"><div class="tabs" role="tablist" aria-label="业务环节">{tabs}</div><div class="stage">{panels}</div></div>'


def featured():
    """site.json 的 featured：第一个做成大图，后面四个是普通卡片。"""
    pick = lambda k, s: SITE.get(k, {}).get(s, 1)
    first, rest = SITE["featured"][0], SITE["featured"][1:5]
    c = BY_SLUG[first]
    m = c["metrics"][pick("featured_metric", first) - 1]
    pic = c["images"][pick("featured_image", first) - 1]
    big = (f'<a class="big" href="cases/{e(c["slug"])}.html">{img(pic["src"], "", lazy=False, n=960)}'
           f'<p class="tag"><b>{e(m["value"])}</b>{e(m["label"])}</p>'
           f'<div><small>{e(STAGES[c["stage"]]["short"])} · {e(c.get("industry"))}</small><h3>{e(c["title"])}</h3><p>{e(c.get("summary"))}</p></div></a>')
    return big + "".join(card(BY_SLUG[s], "", pick("featured_metric", s), pick("featured_image", s)) for s in rest)


def wall():
    """案例图墙：两排案例做出来的图，自己慢慢滚。每排的内容放两遍，才能首尾相接；第二遍不给读屏和键盘。"""
    used = set(SITE["featured"]) | {d["slug"] for d in SITE["demo"].values()}
    cs = take_turns([[c for c in CASES if c["stage"] == st and c.get("images") and c["slug"] not in used] for st in STAGE_ORDER])[:28]
    out = ""
    for row in (cs[::2], cs[1::2]):
        once = lambda hide: "".join(
            f'<a href="cases/{e(c["slug"])}.html" title="{e(c["title"])}"{" tabindex=-1 aria-hidden=true" if hide else ""}>'
            f'{img(c["images"][0]["src"], "" if hide else c["title"], n=480)}</a>' for c in row)
        out += f'<div class="belt"><div>{once(False)}{once(True)}</div></div>'
    return f'<div class="wall">{out}</div>'


def flow():
    by = {g["stage"]: g for g in GUIDES}
    out = ""
    for k, st in enumerate([s for s in STAGE_ORDER if s in by], 1):
        s = STAGES[st]
        out += f'<li><a href="guides/{st}.html"><i>{k:02d}</i><span><b>{e(s["short"])}</b>{e(s["desc"])}</span></a></li>'
    return f'<ol class="flow">{out}</ol>'


def bento():
    c, n, d, mk, f = HUB["courses"], HUB["news"], HUB["docs"], HUB["market"], HUB["partners"]["fde"]
    vids = "".join(f'<li><a href="courses.html#{c["groups"][0]["id"]}">{PLAY}<span>{e(v["title"])}</span><em>{e(v.get("time"))}</em></a></li>'
                   for v in c["groups"][0]["sections"][0]["videos"][:4])
    up = n["updates"][0]
    day = f'{int(up["date"][5:7])} 月 {int(up["date"][8:])} 日'
    older = "".join(f'<li><b>{e(u["version"])}</b>{e("、".join(u["tags"]))}</li>' for u in n["updates"][1:4])
    by = {i["slug"]: i for g in d["groups"] for i in g["items"]}
    docs = "".join(f'<li><a href="{e(d["base"] + s)}" target="_blank" rel="noopener">{e(by[s]["title"])}{icon("ext")}</a></li>' for s in DOCS)
    needs = "".join(f'<li>{e(x["text"])}</li>' for x in mk["needs"])
    return f"""<div class="bento">
  <div class="bt b-course">
    <div><span class="eb">课程中心</span><h3><b data-n="{video_count()}">{video_count()}</b> 支视频教程</h3>
      <p>从装好软件到带团队一起用，大多一两分钟一支。</p>{link('courses.html', '去看课程' + icon('arrow'), 'btn inv')}</div>
    <ul class="vl">{vids}</ul>
  </div>
  <a class="bt b-news" href="news.html">
    <span class="eb">资讯</span><h3>{e(up["version"])} 版本更新<time datetime="{up["date"]}">{day}</time></h3>
    <p>{e(up["summary"])}</p>
    <ul class="nl">{older}</ul>
  </a>
  <div class="bt b-docs">
    <span class="eb">文档</span><h3><b>{sum(len(g["items"]) for g in d["groups"])}</b> 篇帮助文档</h3>
    <ul class="dl">{docs}</ul>{link('docs.html', '全部文档' + icon('arrow'), 'go')}
  </div>
  <div class="bt b-market">
    <span class="eb">需求市场</span><h3>说出你想让它做的事</h3>
    <div class="tick"><ul>{needs}</ul><ul aria-hidden="true">{needs}</ul></div>
    <p class="acts">{link('market.html#post', '发布需求', 'btn')}{link('market.html', f'看 {len(mk["needs"])} 条需求' + icon('arrow'), 'go')}</p>
  </div>
  <a class="bt b-partner" href="partners.html">
    <span class="eb">合作</span><h3>{e(f["title"])}</h3>
    <p class="bn"><b>{e(f["stats"][1][0])}</b>{e(f["stats"][1][1])}</p>
    <span class="btn">了解合作{icon('arrow')}</span>
  </a>
</div>"""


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
    # 标题里的“Accio Work”不拆开，手机上要换行就整个换到下一行
    lines = [" ".join(f'<span class="nb">{e(w)}</span>' for w in x.replace("Accio Work", "\0Accio\xa0Work\0").split("\0") if w.strip())
             for x in SITE["hero_title"].split("\n")]
    title = "<br>".join(lines[:-1] + [f"<em>{lines[-1]}</em>"])
    body = f"""
<div class="aura" aria-hidden="true"><i></i><i></i><i></i></div>
<section class="hero w">
  <h1>{title}</h1>
  <form class="ask" action="cases/index.html" role="search">
    <input name="q" type="search" id="ask" autocomplete="off" placeholder="你想做什么？比如：给产品做一套主图" data-asks="{e('|'.join(ASKS))}" aria-label="搜索案例">
    <button type="submit" aria-label="搜索">{icon('up')}</button>
  </form>
  <ul class="counts">{counts()}</ul>
  {demo()}
</section>

<section class="sec rv">
  <div class="w">{head('用户案例', '今天值得看的案例')}<div class="feat">{featured()}</div></div>
  {wall()}
  <p class="more">{link('cases/index.html', f'全部 {num(TOTAL)} 个案例' + icon('arrow'), 'btn')}</p>
</section>

<section class="sec w rv">
  {head('实践指南', '从选品到成交，每一步都有指南')}
  {flow()}
</section>

<section class="sec w rv">
  {head('不止案例', '学、查、问、合作，都在这里')}
  {bento()}
</section>

<section class="sec w rv">
  {head('商家故事', '用它赚到钱的真实生意人')}
  <div class="ppl">{people()}</div>
</section>

<section class="end w rv" style="max-width:1104px">
  <h2>第一次用？半小时跑通第一个任务</h2>
  <p class="acts">{link(SITE['download_url'], '免费下载', 'btn', True)}{link('start.html', '看新手入门', 'btn lite')}</p>
</section>
"""
    return {"index.html": page(f"{SITE['name']}｜{SITE['tagline']}", body, "", "home", scripts=script("", "home"))}
