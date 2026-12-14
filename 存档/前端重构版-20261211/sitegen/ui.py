"""各页共用的零件：图标、图片、卡片、对话、表格、目录、页面外壳。"""
import hashlib
import html
import re

from .content import ASSETS, SITE, STAGES

ICONS = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "copy": '<rect x="8" y="8" width="11.5" height="11.5" rx="2"/><path d="M5 15.5V6.5A2 2 0 0 1 7 4.5h8.5"/>',
    "ext": '<path d="M14 5h5v5M19 5l-8 8M11 6H7a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2v-4"/>',
}


def e(s):
    return html.escape(str("" if s is None else s), quote=True)


def num(n):
    return f"{n:,}"


def icon(name):
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def link(href, text, cls="", ext=False):
    out = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} href="{e(href)}"{out}>{text}</a>'


# ---------- 图片 ----------
def small(src, n=720):
    """阿里图床的大图加后缀取小图，列表和图库不用下整张。"""
    return f"{src}_{n}x{n}q80.jpg_.webp" if re.fullmatch(r"https://sc0\d\.alicdn\.com/kf/[^?]+\.(png|jpg)", src) else src


def img(src, alt="", lazy=True, gone="this.remove()"):
    """gone：图片打不开时怎么收拾，默认把图去掉，露出底下的数字块。"""
    return (f'<img src="{e(small(src))}" alt="{e(alt)}" referrerpolicy="no-referrer"'
            f'{" loading=lazy" if lazy else ""} onerror="{gone}">')


def informative(alt):
    """图注只留有用的部分：“第 2 步生成的大理石壁炉图片”显示“大理石壁炉图片”，“第 3 步生成的图片”不显示。"""
    m = re.match(r"第 ?\d+ ?步(?:（([^）]*)）)?(?:生成|做出|产出|得到)?的?(.*)", alt or "")
    if not m:
        return alt or ""
    return (m[1] or "") if m[2] in ("", "图片", "配图", "产品图", "效果图", "图") else m[2]


def figure(i, lazy=True):
    cap = informative(i.get("alt"))
    return (f'<figure><a href="{e(i["src"])}" target="_blank" rel="noopener">'
            f'{img(i["src"], i.get("alt", ""), lazy, "this.closest(&#39;figure&#39;).remove()")}</a>'
            f'{f"<figcaption>{e(cap)}</figcaption>" if cap else ""}</figure>')


# ---------- 案例卡片 ----------
def first_metric(c):
    m = (c.get("metrics") or [{}])[0]
    return str(m.get("value", "")), str(m.get("label", ""))


def card(c, base):
    """和 assets/js/library.js 里的 card() 是同一个样子，改一处要改两处。"""
    v, l = first_metric(c)
    pics = c.get("images") or []
    pic = img(pics[0]["src"]) if pics else ""
    return (f'<a class="card" href="{base}cases/{e(c["slug"])}.html">'
            f'<div class="pic st-{c["stage"]}"><b{" class=long" if len(v) > 5 else ""}>{e(v)}</b><span>{e(l)}</span>{pic}</div>'
            f'<h3>{e(c["title"])}</h3><p>{e(c.get("summary"))}</p>'
            f'<small>{e(STAGES[c["stage"]]["short"])} · {e(c.get("industry"))}</small></a>')


# ---------- 正文 ----------
def table(t):
    if not t or not t.get("rows"):
        return ""
    head = "".join(f"<th>{e(h)}</th>" for h in t.get("head") or [])
    rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["rows"])
    return f'<div class="tbl" tabindex="0"><table>{f"<thead><tr>{head}</tr></thead>" if head else ""}<tbody>{rows}</tbody></table></div>'


def ul(items, cls=""):
    return f'<ul class="{cls or "dots"}">' + "".join(f"<li>{e(x)}</li>" for x in items or []) + "</ul>" if items else ""


def say(text):
    return f'<p class="say"><span class="vh">你说：</span>{e(text)}</p>'


def prompt(text, note=""):
    """能整段复制的提示词，【】里是要换成自己内容的地方，标出来。"""
    shown = re.sub(r"【[^】]*】", lambda m: f"<mark>{m[0]}</mark>", e(text))
    return (f'<div class="prompt"><p>{shown}</p><button class="copy" type="button" data-copy="{e(text)}">{icon("copy")}<span>复制</span></button>'
            f'{f"<small>{e(note)}</small>" if note else ""}</div>')


class Sections:
    """攒正文各节，同时攒目录。空的节不出现。"""

    def __init__(self):
        self.items = []

    def add(self, id_, title, inner, sub=()):
        if inner:
            self.items.append((id_, title, inner, sub))

    def body(self):
        return "".join(f'<section class="blk" id="{i}"><h2>{e(t)}</h2>{h}</section>' for i, t, h, _ in self.items)

    def toc(self):
        out = ""
        for i, t, _, sub in self.items:
            out += f'<a href="#{i}">{e(t)}</a>' + "".join(f'<a class="sub" href="#{j}">{e(x)}</a>' for j, x in sub)
        return f'<nav class="toc" aria-label="本页内容">{out}</nav>'


# ---------- 页面外壳 ----------
def version():
    """样式或脚本一改，网址后缀就变，浏览器不会用旧缓存。"""
    h = hashlib.md5()
    for p in sorted([*ASSETS.glob("css/*.css"), *ASSETS.glob("js/*.js")]):
        h.update(p.read_bytes())
    return h.hexdigest()[:8]


VER = version()
NAV = [("guides", "实践指南", "指南", "guides/index.html"), ("cases", "用户案例", "案例", "cases/index.html"),
       ("start", "新手入门", "入门", "start.html")]


def script(base, name):
    return f'<script src="{base}assets/js/{name}.js?v={VER}" defer></script>'


def page(title, body, base, active="", desc="", scripts=""):
    nav = "".join(f'<a href="{base}{u}"{" aria-current=page" if k == active else ""}><span class="full">{t}</span><span class="abbr">{s}</span></a>'
                  for k, t, s, u in NAV)
    foot = "".join(link(SITE[k], t, ext=True) for k, t in (
        ("official_cases_url", "官方英文案例库"), ("agents_url", "官方智能体"), ("help_url", "帮助中心"), ("pricing_url", "套餐价格")))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc or SITE['hero_sub'])}">
<link rel="icon" href="{base}assets/favicon.svg">
<link rel="stylesheet" href="{base}assets/style.css?v={VER}">
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{base}index.html"><img src="{base}assets/logo.svg" alt="Accio" width="70" height="20"><b>Work</b><span>案例库</span></a>
  <nav class="nav" aria-label="主导航">{nav}</nav>
  {link(SITE['download_url'], '免费下载', 'btn', True)}
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
  <p>演示原型。案例改写自 Accio Work 官方英文案例库，买家和店铺信息已脱敏。</p>
  <nav aria-label="官方链接">{foot}</nav>
</div></footer>
{script(base, 'common')}
{scripts}
</body>
</html>
"""
