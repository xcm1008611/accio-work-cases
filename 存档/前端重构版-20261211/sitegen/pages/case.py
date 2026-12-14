"""案例详情页。"""
from ..content import CASES, GUIDE_BY_STAGE, SITE, STAGES
from ..ui import Sections, card, e, figure, icon, link, page, prompt, say, table, ul


def steps(c):
    out = "".join(f'<li>{say(s.get("prompt"))}<div class="reply"><p>{e(s.get("result"))}</p>{table(s.get("table"))}</div></li>' for s in c.get("steps") or [])
    if not out:
        return ""
    more = ""
    total, shown = c.get("prompt_count") or 0, len(c["steps"])
    if c.get("share_url") and total > shown:
        more = f'<p class="note">这里列了 {shown} 个关键步骤，完整对话共 {total} 轮。{link(c["share_url"], "看完整对话" + icon("ext"), "go", True)}</p>'
    return f'<ol class="chat">{out}</ol>{more}'


def sections(c):
    s = Sections()
    s.add("bg", "背景", f'<p>{e(c["background"])}</p>' if c.get("background") else "")
    if c.get("before") or c.get("after"):
        s.add("vs", "以前和现在", f'<div class="vs"><div><h3>以前</h3>{ul(c.get("before"))}</div><div class="now"><h3>用 Accio Work</h3>{ul(c.get("after"))}</div></div>')
    s.add("steps", "怎么做的", steps(c))
    s.add("out", "最后拿到了什么", f'<p>{e(c["output"])}</p>' if c.get("output") else "")
    s.add("replay", "复制提示词，自己试一遍", "".join(prompt(r.get("prompt"), r.get("note")) for r in c.get("replay") or []))
    take = "".join(f'<div><dt>{e(t.get("title"))}</dt><dd>{e(t.get("text"))}</dd></div>' for t in c.get("takeaways") or [])
    s.add("take", "可以借鉴的经验", f'<dl class="take">{take}</dl>' if take else "")
    s.add("pit", "注意事项", ul(c.get("pitfalls"), "pit"))
    s.add("faq", "常见问题", "".join(f'<details><summary>{e(f.get("q"))}</summary><p>{e(f.get("a"))}</p></details>' for f in c.get("faq") or []))
    return s


def related(c):
    """同环节里先找同行业的，再按位置往后取，免得每页都推荐同样三个。"""
    same = [x for x in CASES if x["stage"] == c["stage"]]
    k = same.index(c)
    return sorted(same[k + 1:] + same[:k], key=lambda x: not (x.get("industry") == c.get("industry") != "其他"))[:3]


def build_one(c):
    st, g, secs = STAGES[c["stage"]], GUIDE_BY_STAGE.get(c["stage"]), sections(c)
    meta = [c.get("role"), c.get("industry"), "、".join(c.get("platforms") or []),
            f'{c["prompt_count"]} 轮对话' if c.get("prompt_count") else "", f'用了{c["agent"]}' if c.get("agent") else "",
            f'更新于 {c["updated"]}' if c.get("updated") else ""]
    metrics = "".join(f'<div><dd{" class=long" if len(str(m.get("value"))) > 6 else ""}>{e(m.get("value"))}</dd><dt>{e(m.get("label"))}</dt></div>' for m in (c.get("metrics") or [])[:4])
    acts = (link(c["share_url"], "在 Accio Work 里照着做", "btn", True) if c.get("share_url") else "") + \
           (link(c["source_url"], "英文原文" + icon("ext"), "btn line", True) if c.get("source_url") else "")
    pics = (c.get("images") or [])[:6]
    guide = link(f'../guides/{c["stage"]}.html', f'<span>{e(st["short"])}指南</span><b>{e(g["title"])}</b>{icon("arrow")}', "next") if g else ""
    body = f"""
<article>
  <header class="doc-h"><div class="wrap">
    <nav class="crumb" aria-label="位置">{link('index.html', '用户案例')}{link(f'index.html?stage={c["stage"]}', e(st['short']))}</nav>
    <h1>{e(c['title'])}</h1>
    <p class="lead">{e(c.get('summary'))}</p>
    <p class="meta">{''.join(f'<span>{e(m)}</span>' for m in meta if m)}</p>
    <div class="doc-f"><dl class="metrics">{metrics}</dl><p class="acts">{acts}</p></div>
  </div></header>
  {f'<div class="strip" tabindex="0" aria-label="案例里生成的图片">{"".join(figure(i, lazy=False) for i in pics)}</div>' if pics else ''}
  <div class="wrap doc">{secs.toc()}<div class="doc-b">{secs.body()}{guide}</div></div>
</article>
<section class="sec more-s"><div class="wrap">
  <div class="sec-h"><h2>同环节的其他案例</h2>{link(f'index.html?stage={c["stage"]}', f'全部{e(st["short"])}案例' + icon('arrow'), 'go')}</div>
  <div class="grid">{''.join(card(x, '../') for x in related(c))}</div>
</div></section>
"""
    return page(f"{c['title']}｜{SITE['name']}", body, "../", "cases", c.get("summary", ""))


def build():
    return {f"cases/{c['slug']}.html": build_one(c) for c in CASES}
