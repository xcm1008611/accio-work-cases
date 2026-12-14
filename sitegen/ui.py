"""各页共用的零件：图标、图片、卡片、对话、表格、提示词、页面外壳。"""
import hashlib
import html
import os
import re

from .content import ASSETS, SITE, STAGES

ICONS = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "copy": '<rect x="8" y="8" width="11.5" height="11.5" rx="2"/><path d="M5 15.5V6.5A2 2 0 0 1 7 4.5h8.5"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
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


def img(src, alt="", lazy=True, gone="this.remove()", n=720):
    """gone：图片打不开时怎么收拾，默认把图去掉。n：取多大的小图。"""
    return (f'<img src="{e(small(src, n))}" alt="{e(alt)}" referrerpolicy="no-referrer"'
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
            f'{img(i["src"], i.get("alt", ""), lazy, "this.closest(&#39;figure&#39;).remove()", 960)}</a>'
            f'{f"<figcaption>{e(cap)}</figcaption>" if cap else ""}</figure>')


# ---------- 案例卡片 ----------
def first_metric(c):
    m = (c.get("metrics") or [{}])[0]
    return str(m.get("value", "")), str(m.get("label", ""))


def size(v, mid=4, small_=6):
    """数字越长字越小：返回样式名。"""
    n = len(str(v))
    return "s" if n >= small_ else "m" if n >= mid else ""


def card(c, base, metric=1, image=1):
    """封面：左上大数字，右下斜放一张案例图；没有图就放一张小表，列其余几个数字。
    metric、image 从 1 数，指定封面用第几个数字、第几张图。
    和 assets/js/library.js 里的 card() 是同一个样子，改一处要改两处。"""
    ms = c.get("metrics") or [{}]
    m = ms[min(metric, len(ms)) - 1]
    pics = c.get("images") or []
    if pics:
        art = img(pics[min(image, len(pics)) - 1]["src"], n=720)
    else:
        art = '<ul class="sheet">' + "".join(f'<li><span><b>{e(x.get("value"))}</b>{e(x.get("label"))}</span></li>' for x in ms if x is not m) + "</ul>"
    v = str(m.get("value", ""))
    return (f'<a class="card" href="{base}cases/{e(c["slug"])}.html">'
            f'<div class="cover t-{c["stage"]}"><p><b{f" class={size(v)}" if size(v) else ""}>{e(v)}</b>{e(m.get("label"))}</p>{art}</div>'
            f'<div class="txt"><h3>{e(c["title"])}</h3><small>{e(STAGES[c["stage"]]["short"])} · {e(c.get("industry"))}</small></div></a>')


# ---------- 正文 ----------
def table(t):
    if not t or not t.get("rows"):
        return ""
    head = "".join(f"<th>{e(h)}</th>" for h in t.get("head") or [])
    rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["rows"])
    return f'<div class="tbl" tabindex="0"><table>{f"<thead><tr>{head}</tr></thead>" if head else ""}<tbody>{rows}</tbody></table></div>'


def ul(items, cls=""):
    return f'<ul class="{cls or "dots"}">' + "".join(f"<li>{e(x)}</li>" for x in items or []) + "</ul>" if items else ""


def talk(step):
    """一轮对话：你说的话 + Accio Work 的回复。"""
    return (f'<p class="me"><span class="vh">你说：</span>{e(step.get("prompt"))}</p>'
            f'<div class="ai"><b>Accio Work</b><p>{e(step.get("result"))}</p></div>')


def prompt(text, note=""):
    """能整段复制的提示词，【】里是要换成自己内容的地方，标成绿色。复制出去的文字保留【】。"""
    shown = re.sub(r"【([^】]*)】", r"<mark>\1</mark>", e(text))
    return (f'<div class="pr"><p>{shown}</p><button class="copy btn lite" type="button" data-copy="{e(text)}"><span>复制</span></button>'
            f'{f"<small>{e(note)}</small>" if note else ""}</div>')


def section(id_, title, inner):
    """正文的一节，没内容就不出现。"""
    return f'<section class="sec" id="{id_}"><h2>{e(title)}</h2>{inner}</section>' if inner else ""


def box(inner, cls=""):
    return f'<div class="box{f" {cls}" if cls else ""}">{inner}</div>' if inner else ""


# ---------- 页面外壳 ----------
def version():
    """样式或脚本一改，网址后缀就变，浏览器不会用旧缓存。"""
    h = hashlib.md5()
    for p in sorted([*ASSETS.glob("css/*.css"), *ASSETS.glob("js/*.js")]):
        h.update(p.read_bytes())
    return h.hexdigest()[:8]


VER = version()
NAV = [("cases", "用户案例", "cases/index.html"), ("guides", "实践指南", "guides/index.html"), ("courses", "课程中心", "courses.html"),
       ("docs", "文档", "docs.html"), ("news", "资讯", "news.html"), ("market", "需求市场", "market.html"), ("partners", "合作", "partners.html")]


def script(base, name):
    return f'<script src="{base}assets/js/{name}.js?v={VER}" defer></script>'


# 展示版（GitHub Pages）不让搜索引擎收录：生成时设 ACCIO_NOINDEX=1。不设时页面和原来一样
NOINDEX = '<meta name="robots" content="noindex">\n' if os.environ.get("ACCIO_NOINDEX") else ""


def page(title, body, base, active="", desc="", scripts=""):
    nav = "".join(f'<a href="{base}{u}"{" aria-current=page" if k == active else ""}>{t}</a>' for k, t, u in NAV)
    foot = "".join(link(SITE[k], t, ext=True) for k, t in (
        ("agents_url", "官方智能体"), ("help_url", "帮助中心"), ("pricing_url", "套餐价格")))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc or SITE['hero_sub'])}">
{NOINDEX}<link rel="icon" href="{base}assets/favicon.svg">
<link rel="stylesheet" href="{base}assets/style.css?v={VER}">
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="top w">
  <a class="brand" href="{base}index.html"><img src="{base}assets/logo.svg" alt="Accio" width="77" height="22"><b>Work</b></a>
  <nav class="nav" aria-label="主导航">{nav}</nav>
  <a class="btn" href="{e(SITE['download_url'])}" target="_blank" rel="noopener"><span class="full">免费下载</span><span class="abbr">下载</span></a>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="w">
  <p>演示原型。案例改写自 Accio Work 官方英文案例库，买家和店铺信息已脱敏。</p>
  <nav aria-label="官方链接"><a href="{base}start.html">新手入门</a>{foot}</nav>
</div></footer>
{script(base, 'common')}
{scripts}
</body>
</html>
"""
