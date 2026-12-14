"""新手入门。"""
from ..content import GUIDES, SITE, STAGES
from ..ui import e, icon, link, page, ul


def build():
    st = SITE["start"]
    li = ""
    for x in st["sections"]:
        lk = x.get("link")
        li += f'<li><h2>{e(x["title"])}</h2><div>{ul(x["items"])}{link(lk["url"], e(lk["text"]) + icon("ext"), "go", True) if lk else ""}</div></li>'
    guides = "".join(link(f'guides/{g["stage"]}.html', f'<span>{e(STAGES[g["stage"]]["short"])}</span><b>{e(g["title"])}</b>{icon("arrow")}', "next") for g in GUIDES)
    body = f"""
<section class="doc-h"><div class="wrap"><h1>{e(st['title'])}</h1><p class="lead">{e(st['summary'])}</p></div></section>
<div class="wrap"><ol class="how start">{li}</ol></div>
<section class="sec more-s"><div class="wrap"><div class="sec-h"><h2>然后，挑一件手上的事开始</h2></div><div class="nexts">{guides}</div></div></section>
"""
    return {"start.html": page(f"{st['title']}｜{SITE['name']}", body, "", "start", st["summary"])}
