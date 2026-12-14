"""案例详情页。"""
import re

from ..content import CASES, GUIDE_BY_STAGE, SITE, STAGES, scene_name
from ..ui import box, card, e, figure, icon, img, link, page, prompt, section, size, table, talk, ul


def split_images(c):
    """图注写了“第 N 步”的图放进那一步的对话里，其余的放到图库。"""
    by_step, rest = {}, []
    for i in c.get("images") or []:
        m = re.match(r"第 ?(\d+) ?步", i.get("alt") or "")
        if m and int(m[1]) <= len(c.get("steps") or []):
            by_step.setdefault(int(m[1]), []).append(i)
        else:
            rest.append(i)
    return by_step, rest


def steps(c, by_step):
    out = ""
    for n, s in enumerate(c.get("steps") or [], 1):
        pics = by_step.get(n, [])
        im = f'<div class="im{" two-up" if len(pics) > 1 else ""}">{"".join(figure(i) for i in pics)}</div>' if pics else ""
        out += f'<li class="turn">{talk(s)}{table(s.get("table"))}{im}</li>'
    if not out:
        return ""
    more = ""
    total, shown = c.get("prompt_count") or 0, len(c["steps"])
    if c.get("share_url") and total > shown:
        more = f'<p class="note">这里是 {shown} 个关键步骤，完整对话共 {total} 轮。{link(c["share_url"], "看完整对话" + icon("ext"), "go", True)}</p>'
    return f'<ol>{out}</ol>{more}'


def sections(c):
    by_step, rest = split_images(c)
    vs = ""
    if c.get("before") or c.get("after"):
        old, new = "<h3>以前</h3>" + ul(c.get("before")), "<h3>用 Accio Work</h3>" + ul(c.get("after"))
        vs = f'<div class="vs">{box(old)}{box(new, "now")}</div>'
    bg = (box(f'<p class="text">{e(c["background"])}</p>') if c.get("background") else "") + vs
    take = "".join(box(f'<dt>{e(t.get("title"))}</dt><dd>{e(t.get("text"))}</dd>') for t in c.get("takeaways") or [])
    faq = "".join(f'<details><summary>{e(f.get("q"))}</summary><p>{e(f.get("a"))}</p></details>' for f in c.get("faq") or [])
    return "".join([
        section("bg", "背景", bg),
        section("steps", "他们是这么聊出来的", steps(c, by_step)),
        section("out", "最后拿到了什么", box(f'<p class="text">{e(c["output"])}</p>') if c.get("output") else ""),
        section("gal", "案例里做出的图", f'<div class="gal">{"".join(figure(i) for i in rest)}</div>' if rest else ""),
        section("replay", "换成你的产品试一遍", "".join(prompt(r.get("prompt"), r.get("note")) for r in c.get("replay") or [])),
        section("take", "可以借鉴的经验", f'<dl class="take">{take}</dl>' if take else ""),
        section("pit", "注意事项", box(ul(c.get("pitfalls"), "pit"))),
        section("faq", "常见问题", box(faq, "faq")),
    ])


def related(c):
    """同环节里先找同行业的，再按位置往后取，免得每页都推荐同样三个。"""
    same = [x for x in CASES if x["stage"] == c["stage"]]
    k = same.index(c)
    return sorted(same[k + 1:] + same[:k], key=lambda x: not (x.get("industry") == c.get("industry") != "其他"))[:4]


def side(html, acts):
    """宽屏时正文右边的一栏：本页目录（跟着滚动）和照着做的按钮。目录只列这一页真有的节。"""
    toc = "".join(f'<a href="#{i}">{t}</a>' for i, t in re.findall(r'<section class="sec" id="(\w+)"><h2>(.*?)</h2>', html))
    again = box(f'<h2>换成你的产品试试</h2><p class="acts">{acts}</p>', "try") if acts else ""
    return f'<aside class="side"><nav class="box toc" aria-label="本页目录">{toc}</nav>{again}</aside>'


def build_one(c):
    st, g = STAGES[c["stage"]], GUIDE_BY_STAGE.get(c["stage"])
    meta = [c.get("role"), c.get("industry"), "、".join(c.get("platforms") or []),
            f'{c["prompt_count"]} 轮对话' if c.get("prompt_count") else "", f'用了{c["agent"]}' if c.get("agent") else ""]
    nums = ""
    for m in (c.get("metrics") or [])[:4]:
        cls = size(m.get("value"), 5, 8)
        nums += f'<div><dt>{e(m.get("label"))}</dt><dd{f" class={cls}" if cls else ""}>{e(m.get("value"))}</dd></div>'
    acts = (link(c["share_url"], "在 Accio Work 里照着做", "btn", True) if c.get("share_url") else "") + \
           (link(c["source_url"], "英文原文" + icon("ext"), "btn lite", True) if c.get("source_url") else "")
    pics = (c.get("images") or [])[:3]
    stack = (f'<div class="stack n{len(pics)}">' + "".join(img(i["src"], i.get("alt", ""), lazy=False, n=720 if k == 0 else 480) for k, i in enumerate(pics)) + "</div>") if pics else ""
    main = sections(c)
    sn = scene_name(c["stage"], c["scene"])
    sub = link(f'index.html?stage={c["stage"]}&scene={c["scene"]}', e(sn)) if sn else ""
    guide = link(f'../guides/{c["stage"]}.html', f'<span>{e(st["short"])}指南</span><b>{e(g["title"])}</b>{icon("arrow")}', "next") if g else ""
    body = f"""
<article>
  <header class="head w{'' if pics else ' solo'}">
    <div>
      <nav class="crumb" aria-label="位置">{link('index.html', '用户案例')}{link(f'index.html?stage={c["stage"]}', e(st['short']))}{sub}</nav>
      <h1>{e(c['title'])}</h1>
      <p class="lead">{e(c.get('summary'))}</p>
      <p class="meta">{''.join(f'<span>{e(m)}</span>' for m in meta if m)}</p>
      <p class="acts">{acts}</p>
    </div>
    {stack}
  </header>
  <div class="w"><dl class="nums">{nums}</dl></div>
  <div class="w case"><div class="body">{main}{guide}</div>{side(main, acts)}</div>
</article>
<section class="sec w">
  <h2>看看别的{e(st['short'])}案例</h2>
  <div class="cards four trim3">{''.join(card(x, '../') for x in related(c))}</div>
  <p class="more">{link(f'index.html?stage={c["stage"]}', f'全部{e(st["short"])}案例' + icon('arrow'), 'btn lite')}</p>
</section>
"""
    return page(f"{c['title']}｜{SITE['name']}", body, "../", "cases", c.get("summary", ""))


def build():
    return {f"cases/{c['slug']}.html": build_one(c) for c in CASES}
