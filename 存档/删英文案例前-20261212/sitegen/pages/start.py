"""新手入门。"""
from ..content import GUIDES, SITE, STAGES
from ..ui import e, icon, link, page, ul


def build():
    st = SITE["start"]
    li = ""
    for x in st["sections"]:
        lk = x.get("link")
        li += f'<li class="box"><h2>{e(x["title"])}</h2>{ul(x["items"])}{link(lk["url"], e(lk["text"]) + icon("ext"), "go", True) if lk else ""}</li>'
    guides = "".join(link(f'guides/{g["stage"]}.html', f'<span>{e(STAGES[g["stage"]]["short"])}</span><b>{e(g["title"])}</b>{icon("arrow")}', "next") for g in GUIDES)
    body = f"""
<header class="head solo w"><div><h1>{e(st['title'])}</h1><p class="lead">{e(st['summary'])}</p>
  <p class="acts">{link(SITE['download_url'], '免费下载', 'btn', True)}</p></div></header>
<div class="w"><div class="body"><ol class="how">{li}</ol></div></div>
<section class="sec w"><h2>然后，挑一件手上的事开始</h2><div class="tiles">{guides}</div></section>
"""
    return {"start.html": page(f"{st['title']}｜{SITE['name']}", body, "", "docs", st["summary"])}
