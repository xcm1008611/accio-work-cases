#!/usr/bin/env python3
"""把 content/ 里的 JSON 生成成 site/ 下的静态网页。

用法：python3 build.py
加内容：往 content/cases/ 或 content/guides/ 放一个 JSON，再跑一次即可。
"""
import json, html, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT, ASSETS, OUT = ROOT / "content", ROOT / "assets", ROOT / "site"
SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
STAGES = {s["id"]: s for s in SITE["stages"]}
STAGE_ORDER = [s["id"] for s in SITE["stages"]]
ROLES = SITE["roles"]
e = lambda s: html.escape(str(s if s is not None else ""), quote=True)

ICONS = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5M8.5 12.5l2-2 1.5 1.5 2-2.5"/>',
    "list": '<rect x="4" y="3.5" width="16" height="17" rx="2.5"/><path d="M8 8.5h8M8 12h8M8 15.5h5"/>',
    "image": '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="m4.5 17 4.5-4 3.5 3 3-2.5 4 3.5"/>',
    "chat": '<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4V16A2.5 2.5 0 0 1 4 13.5z"/><path d="M8.5 9h7M8.5 12h4.5"/>',
    "chart": '<path d="M4 20h16"/><rect x="6" y="11" width="3" height="6" rx="1"/><rect x="10.5" y="6" width="3" height="11" rx="1"/><rect x="15" y="9" width="3" height="8" rx="1"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.5 2.6 14.5 0 17M12 3.5c-2.6 2.5-2.6 14.5 0 17"/>',
    "box": '<path d="m12 3.5 8 4.2v8.6l-8 4.2-8-4.2V7.7z"/><path d="m4 7.7 8 4.3 8-4.3M12 12v8.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "copy": '<rect x="8" y="8" width="11.5" height="11.5" rx="2"/><path d="M5 15.5V6.5A2 2 0 0 1 7 4.5h8.5"/>',
    "ext": '<path d="M14 5h5v5M19 5l-8 8M11 6H7a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2v-4"/>',
}


def icon(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


# ---------- 读内容 ----------
def load(dirname):
    items, bad = [], []
    for p in sorted((CONTENT / dirname).glob("*.json")):
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as ex:
            bad.append(f"{p.name}: {ex}")
    return items, bad


CASES, bad_c = load("cases")
GUIDES, bad_g = load("guides")
warn = bad_c + bad_g
for c in CASES:
    for k in ("slug", "stage", "title", "summary", "role", "industry", "steps"):
        if not c.get(k):
            warn.append(f"案例 {c.get('slug')} 缺字段 {k}")
    if c.get("stage") not in STAGES:
        warn.append(f"案例 {c.get('slug')} 环节不认识：{c.get('stage')}")
    if c.get("role") not in ROLES:
        warn.append(f"案例 {c.get('slug')} 身份不在名单：{c.get('role')}")
CASES = [c for c in CASES if c.get("stage") in STAGES and c.get("slug")]
# batch：第一批精选排前面，后来补的排后面；同一批里有图的在前
CASES.sort(key=lambda c: (STAGE_ORDER.index(c["stage"]), c.get("batch", 1), not c.get("images"), -len(c.get("images") or []), c["slug"]))
BY_SLUG = {c["slug"]: c for c in CASES}
GUIDES = [g for g in GUIDES if g.get("stage") in STAGES]
GUIDES.sort(key=lambda g: STAGE_ORDER.index(g["stage"]))
GUIDE_BY_STAGE = {g["stage"]: g for g in GUIDES}


# 官方英文库全量（tools/import_official.py 生成）
OFF_DIR = CONTENT / "official"
OFFICIAL = json.loads((OFF_DIR / "all.json").read_text(encoding="utf-8")) if (OFF_DIR / "all.json").exists() else []
ALL_STAGES = STAGE_ORDER + ["other"]
STAGE_SHORT = {s["id"]: s["short"] for s in SITE["stages"]}
STAGE_SHORT["other"] = "其他"
TOTAL = len(CASES) + sum(1 for o in OFFICIAL if o["s"] not in BY_SLUG)


def num(n):
    return f"{n:,}"


def stage_total(st):
    return sum(1 for c in CASES if c["stage"] == st) + sum(1 for o in OFFICIAL if o["st"] == st and o["s"] not in BY_SLUG)


def mixed(cases):
    """各环节轮流出场，避免列表页第一屏全是同一个环节。"""
    cols = [[c for c in cases if c["stage"] == st] for st in STAGE_ORDER]
    out = []
    for i in range(max((len(x) for x in cols), default=0)):
        out += [x[i] for x in cols if i < len(x)]
    return out


# ---------- 公共外壳 ----------
def page(title, body, base, active="", desc=""):
    nav = [("home", "首页", "index.html"), ("guides", "实践指南", "guides/index.html"),
           ("cases", "用户案例", "cases/index.html"), ("start", "新手入门", "start.html")]
    links = "".join(f'<a href="{base}{u}"{" class=on" if k == active else ""}>{t}</a>' for k, t, u in nav)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc or SITE['hero_sub'])}">
<link rel="icon" href="{base}assets/favicon.svg">
<link rel="stylesheet" href="{base}assets/style.css">
</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{base}index.html"><img src="{base}assets/logo.svg" alt="Accio" width="70" height="20"><span>Work</span><em>案例库</em></a>
    <nav class="nav">{links}</nav>
    <a class="btn btn-dark btn-s" href="{e(SITE['download_url'])}" target="_blank" rel="noopener">免费下载</a>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div><b>Accio Work 案例库</b><p>演示原型。案例改写自 Accio Work 官方英文案例库，买家和店铺信息已做脱敏。</p></div>
    <div class="foot-links">
      <a href="{e(SITE['official_cases_url'])}" target="_blank" rel="noopener">官方英文案例库</a>
      <a href="{e(SITE['agents_url'])}" target="_blank" rel="noopener">官方智能体</a>
      <a href="{e(SITE['help_url'])}" target="_blank" rel="noopener">帮助中心</a>
      <a href="{e(SITE['pricing_url'])}" target="_blank" rel="noopener">套餐价格</a>
    </div>
  </div>
</footer>
<script src="{base}assets/app.js"></script>
</body>
</html>
"""


def tags(c, link_base=None):
    st = STAGES[c["stage"]]
    out = [f'<span class="tag tag-st">{e(st["short"])}</span>', f'<span class="tag">{e(c.get("role"))}</span>',
           f'<span class="tag">{e(c.get("industry"))}</span>']
    return "".join(out)


def cap(alt):
    """“第 3 步生成的图片”这种没信息量的图注不显示。"""
    return "" if not alt or re.fullmatch(r"第 ?\d+ ?步(生成|做出|产出|得到)?的?(图片|配图|产品图|效果图|图)?", alt) else f"<figcaption>{e(alt)}</figcaption>"


def small(src, n=720):
    """阿里图床的大图加后缀取小图，列表和图库不用下整张。"""
    return f"{src}_{n}x{n}q80.jpg_.webp" if re.fullmatch(r"https://sc0\d\.alicdn\.com/kf/[^?]+\.(png|jpg)", src) else src


def thumb(c, lazy=True):
    imgs = c.get("images") or []
    st = STAGES[c["stage"]]
    m = (c.get("metrics") or [{}])[0]
    tile = (f'<div class="tile tile-{c["stage"]}">{icon(st["icon"], "tile-ic")}'
            f'<b>{e(m.get("value", ""))}</b><span>{e(m.get("label", ""))}</span></div>')
    if imgs:
        return (f'<div class="thumb">{tile}<img src="{e(small(imgs[0]["src"]))}" alt="{e(imgs[0].get("alt", ""))}" '
                f'referrerpolicy="no-referrer"{" loading=lazy" if lazy else ""} onerror="this.remove()"></div>')
    return f'<div class="thumb">{tile}</div>'


def card(c, base):
    plats = " ".join(c.get("platforms") or [])
    kw = " ".join([c["title"], c.get("summary", ""), c.get("industry", ""), c.get("role", ""), plats, c.get("agent", ""),
                   STAGES[c["stage"]]["name"], c.get("background", "")] + [t.get("title", "") for t in c.get("takeaways") or []])
    return (f'<a class="card" href="{base}cases/{e(c["slug"])}.html" data-slug="{e(c["slug"])}" data-stage="{e(c["stage"])}" data-role="{e(c.get("role"))}" '
            f'data-industry="{e(c.get("industry"))}" data-plat="{e(plats)}" data-kw="{e(kw.lower())}">'
            f'{thumb(c)}<div class="card-b"><div class="tags">{tags(c)}</div>'
            f'<h3>{e(c["title"])}</h3><p>{e(c.get("summary"))}</p></div></a>')


def prompt_box(text, note=""):
    n = f'<p class="pnote">{e(note)}</p>' if note else ""
    return (f'<div class="prompt"><div class="prompt-t">{e(text)}</div>'
            f'<button class="copy" type="button" data-copy="{e(text)}">{icon("copy")}<span>复制</span></button>{n}</div>')


def table(t):
    if not t or not t.get("rows"):
        return ""
    head = "".join(f"<th>{e(h)}</th>" for h in t.get("head") or [])
    rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["rows"])
    return f'<div class="tbl"><table>{"<thead><tr>" + head + "</tr></thead>" if head else ""}<tbody>{rows}</tbody></table></div>'


def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{e(x)}</li>" for x in items or []) + "</ul>"


# ---------- 首页 ----------
def build_home():
    base = ""
    title_html = "<br>".join(e(x) for x in SITE["hero_title"].split("\n"))
    stats = [(num(TOTAL), "个真实案例"), (len(CASES), "个中文全文"), (len(GUIDES), "篇实践指南"), (len(STAGES), "个业务环节")]
    stats_h = "".join(f"<div><b>{e(v)}</b><span>{e(l)}</span></div>" for v, l in stats)
    stage_h = ""
    for s in SITE["stages"]:
        n = num(stage_total(s["id"]))
        g = GUIDE_BY_STAGE.get(s["id"])
        href = f'guides/{s["id"]}.html' if g else f'cases/index.html?stage={s["id"]}'
        stage_h += (f'<a class="stage" href="{href}">{icon(s["icon"], "stage-ic")}<div><h3>{e(s["name"])}</h3>'
                    f'<p>{e(s["desc"])}</p><span class="stage-n">{n} 个案例</span></div></a>')
    stage_h += (f'<a class="stage stage-all" href="cases/index.html">{icon("arrow", "stage-ic")}<div><h3>浏览全部案例</h3>'
                f'<p>按环节、身份、行业、平台筛选</p><span class="stage-n">{num(TOTAL)} 个案例</span></div></a>')
    role_h = "".join(f'<a class="chip" href="cases/index.html?role={e(r)}">{e(r)}<i>{sum(1 for c in CASES if c.get("role") == r)}</i></a>'
                     for r in ROLES if any(c.get("role") == r for c in CASES))
    feat = [BY_SLUG[s] for s in SITE["featured"] if s in BY_SLUG] or CASES[:6]
    feat_h = "".join(card(c, base) for c in feat[:6])
    story_h = "".join(
        f'<a class="story" href="cases/index.html?stage={e(s["stage"])}"><p>{e(s["text"])}</p>'
        f'<div class="who"><span class="ava">{e(s["name"][0])}</span><div><b>{e(s["name"])}</b><span>{e(s["role"])}</span></div></div></a>'
        for s in SITE["stories"])
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="eyebrow">{e(SITE['tagline'])}</p>
    <h1>{title_html}</h1>
    <p class="lead">{e(SITE['hero_sub'])}</p>
    <form class="search" action="cases/index.html" method="get" role="search">
      {icon('search')}
      <input name="q" type="search" placeholder="搜：询盘、直通车、主图…" aria-label="搜索案例">
      <button class="btn btn-dark" type="submit">搜索</button>
    </form>
    <div class="stats">{stats_h}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-h"><h2>你现在卡在哪一步？</h2><p>选一个环节，先看怎么做，再看别人的案例。</p></div>
    <div class="stages">{stage_h}</div>
    <div class="roles"><span>或者按身份找：</span>{role_h}</div>
  </div>
</section>

<section class="sec sec-tint">
  <div class="wrap">
    <div class="sec-h"><h2>精选案例</h2><a class="more" href="cases/index.html">全部 {num(TOTAL)} 个案例 {icon('arrow')}</a></div>
    <div class="grid">{feat_h}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-h"><h2>他们用 Accio Work 做成了生意</h2><p>来自官网的商家故事。</p></div>
    <div class="stories">{story_h}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="cta">
      <div><h2>第一次用？</h2><p>下载、装智能体、设权限、省积分，四步跑通第一个任务。</p></div>
      <div class="cta-b"><a class="btn btn-dark" href="start.html">看新手入门</a><a class="btn btn-line" href="{e(SITE['download_url'])}" target="_blank" rel="noopener">免费下载</a></div>
    </div>
  </div>
</section>
"""
    (OUT / "index.html").write_text(page(f"{SITE['name']}｜{SITE['tagline']}", body, base, "home"), encoding="utf-8")


# ---------- 案例库 ----------
def build_cases_index():
    base = "../"
    def chips(name, opts, all_label):
        h = f'<button type="button" class="chip on" data-f="{name}" data-v="">{all_label}</button>'
        return h + "".join(f'<button type="button" class="chip" data-f="{name}" data-v="{e(v)}">{e(t)}</button>' for v, t in opts)

    def flat(x):
        if isinstance(x, str):
            return [x]
        if isinstance(x, list):
            return [t for i in x for t in flat(i)]
        if isinstance(x, dict):
            return [t for k, v in x.items() if k not in ("src", "slug", "source_url", "share_url", "images_hidden", "faq", "replay", "pitfalls", "updated") for t in flat(v)]
        return []
    idx = {c["slug"]: " ".join(flat(c) + [STAGES[c["stage"]]["name"]]).lower() for c in CASES}
    (OUT / "assets" / "search.js").write_text("window.CASE_TEXT=" + json.dumps(idx, ensure_ascii=False) + ";", encoding="utf-8")

    # 全部案例的数据：中文全文的排前面，其余各环节轮流排，“其他”放最后
    rows = []
    for c in mixed(CASES):
        m = (c.get("metrics") or [{}])[0]
        imgs = c.get("images") or []
        rows.append({"s": c["slug"], "f": 1, "t": c["title"], "d": c.get("summary", ""), "st": c["stage"], "ind": c.get("industry", ""),
                     "pl": c.get("platforms") or [], "r": c.get("role", ""), "img": small(imgs[0]["src"]) if imgs else "",
                     "m": [m.get("value", ""), m.get("label", "")]})
    rest = [o for o in OFFICIAL if o["s"] not in BY_SLUG]
    cols = [sorted((o for o in rest if o["st"] == st), key=lambda o: not o["img"]) for st in STAGE_ORDER]  # 有图的排前面
    for i in range(max((len(x) for x in cols), default=0)):
        for x in cols:
            if i < len(x):
                rows.append(x[i])
    rows += [o for o in rest if o["st"] == "other"]
    PRE = "https://www.accio.com/wow/usecase-"
    data = []
    for r in rows:
        if r.get("f"):
            data.append(r)
            continue
        d = {"s": r["s"], "t": r["t"] or r["e"], "st": r["st"]}
        if r["t"]:
            d["e"] = r["e"]
        if r["h"] != f"{PRE}{r['s']}.html":
            d["h"] = r["h"]
        if r["ind"] and r["ind"] != "其他":
            d["ind"] = r["ind"]
        if r["pl"]:
            d["pl"] = r["pl"]
        if r["img"]:
            d["img"] = r["img"] if r["img"].startswith("http") else "../assets/" + r["img"]
        data.append(d)
    meta = {st: {"n": STAGE_SHORT[st], "i": icon(STAGES[st]["icon"] if st in STAGES else "list", "tile-ic")} for st in ALL_STAGES}
    (OUT / "assets" / "all-cases.js").write_text(
        "window.STAGE_META=" + json.dumps(meta, ensure_ascii=False, separators=(",", ":")) +
        ";window.ALL_CASES=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
    if (OFF_DIR / "thumbs").exists():
        used = {r["img"].split("/")[-1] for r in rest if r["img"] and not r["img"].startswith("http")}
        (OUT / "assets" / "thumbs").mkdir(parents=True, exist_ok=True)
        for f in (OFF_DIR / "thumbs").iterdir():
            if f.name in used:
                shutil.copy2(f, OUT / "assets" / "thumbs" / f.name)

    ind_all = "机械设备 五金工具 汽配 消费电子 家居家具 服装鞋包 珠宝饰品 美妆个护 宠物用品 运动户外 建材 包装印刷 食品饮料 医疗健康 礼品玩具 工业材料".split()
    have_i = {d.get("ind") for d in data}
    inds = [x for x in ind_all if x in have_i] + sorted(have_i - set(ind_all) - {None, "", "其他"})
    plat_all = "阿里国际站 1688 亚马逊 独立站 TikTok 领英 邮件 WhatsApp 海关数据 谷歌".split()
    have_p = {p for d in data for p in d.get("pl") or []}
    plats = [x for x in plat_all if x in have_p] + sorted(have_p - set(plat_all))
    opt = lambda xs: "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in xs)
    stage_opts = [(st, STAGE_SHORT[st]) for st in ALL_STAGES if any(d["st"] == st for d in data)]
    body = f"""
<section class="phead">
  <div class="wrap">
    <h1>用户案例</h1>
    <p>{num(len(data))} 个真实任务，全部来自官方案例库。其中 {len(CASES)} 个有中文全文，其余点开看英文原文。</p>
  </div>
</section>
<section class="wrap filters" id="filters">
  <div class="frow"><span class="flabel">环节</span><div class="chips">{chips('stage', stage_opts, '全部')}</div></div>
  <div class="frow frow-in">
    <label class="sel"><select data-f="industry" aria-label="行业"><option value="">全部行业</option>{opt(inds)}</select></label>
    <label class="sel"><select data-f="plat" aria-label="平台"><option value="">全部平台</option>{opt(plats)}</select></label>
    <label class="sel"><select data-f="role" aria-label="身份"><option value="">全部身份</option>{opt([r for r in ROLES if any(c.get('role') == r for c in CASES)])}</select></label>
    <label class="q">{icon('search')}<input type="search" data-f="q" placeholder="搜关键词" aria-label="搜关键词"></label>
  </div>
</section>
<section class="wrap" id="list">
  <p class="count"><span id="count">{num(len(data))}</span> 个案例
    <button type="button" class="chip chip-s" id="onlyzh" aria-pressed="false">只看中文全文</button>
    <button type="button" class="reset" id="reset" hidden>清空筛选</button></p>
  <div class="grid" id="grid"></div>
  <div class="rows" id="rows"></div>
  <nav class="pager" id="pager" aria-label="翻页"></nav>
  <div class="empty" id="empty" hidden>
    <p>没有符合条件的案例。</p>
    <button type="button" class="btn btn-line" id="reset2">清空筛选</button>
  </div>
  <noscript><p class="empty">案例列表需要打开浏览器的 JavaScript。也可以直接看<a href="{e(SITE['official_cases_url'])}">官方英文案例库</a>。</p></noscript>
</section>
<script src="../assets/search.js"></script>
<script src="../assets/all-cases.js"></script>
"""
    (OUT / "cases" / "index.html").write_text(page(f"用户案例｜{SITE['name']}", body, base, "cases"), encoding="utf-8")


def build_case(c):
    base = "../"
    st = STAGES[c["stage"]]
    g = GUIDE_BY_STAGE.get(c["stage"])
    metrics = "".join(f'<div><b>{e(m.get("value"))}</b><span>{e(m.get("label"))}</span></div>' for m in (c.get("metrics") or [])[:4])
    meta = []
    if c.get("updated"):
        meta.append(f'更新于 {e(c["updated"])}')
    if c.get("prompt_count"):
        meta.append(f'共 {e(c["prompt_count"])} 轮对话')
    if c.get("agent"):
        meta.append(f'智能体：{e(c["agent"])}')
    if c.get("platforms"):
        meta.append("、".join(e(p) for p in c["platforms"]))
    secs, toc = [], []

    def sec(id_, title, inner):
        if not inner:
            return
        toc.append((id_, title))
        secs.append(f'<section class="blk" id="{id_}"><h2>{e(title)}</h2>{inner}</section>')

    sec("bg", "背景", f'<p>{e(c.get("background"))}</p>' if c.get("background") else "")
    if c.get("before") or c.get("after"):
        sec("vs", "以前 vs 现在",
            f'<div class="vs"><div class="vs-a"><h3>以前</h3>{ul(c.get("before"))}</div>'
            f'<div class="vs-b"><h3>用 Accio Work</h3>{ul(c.get("after"))}</div></div>')
    steps = ""
    for i, s in enumerate(c.get("steps") or [], 1):
        steps += (f'<li class="step"><span class="num">{i}</span><div class="step-b">'
                  f'<div class="say"><span>你说</span>{e(s.get("prompt"))}</div>'
                  f'<p>{e(s.get("result"))}</p>{table(s.get("table"))}</div></li>')
    n_all = c.get("prompt_count") or 0
    shown = len(c.get("steps") or [])
    more = (f'<p class="hint">这里列了 {shown} 个关键步骤，完整对话共 {n_all} 轮。'
            f'<a href="{e(c["share_url"])}" target="_blank" rel="noopener">看完整对话 {icon("ext")}</a></p>'
            if c.get("share_url") and n_all > shown else "")
    sec("steps", "怎么做的", f'<ol class="steps">{steps}</ol>{more}' if steps else "")
    imgs = c.get("images") or []
    gal = "".join(f'<figure><a href="{e(i["src"])}" target="_blank" rel="noopener"><img src="{e(small(i["src"]))}" alt="{e(i.get("alt"))}" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"></a>'
                  f'{cap(i.get("alt"))}</figure>' for i in imgs[:6])
    out_h = (f'<p>{e(c.get("output"))}</p>' if c.get("output") else "") + (f'<div class="gal">{gal}</div>' if gal else "")
    sec("out", "最后拿到了什么", out_h)
    tk = "".join(f'<li><b>{e(t.get("title"))}</b><span>{e(t.get("text"))}</span></li>' for t in c.get("takeaways") or [])
    sec("take", "可以借鉴的经验", f'<ul class="take">{tk}</ul>' if tk else "")
    rp = "".join(prompt_box(r.get("prompt"), r.get("note")) for r in c.get("replay") or [])
    sec("replay", "复制提示词，自己试一遍",
        (f'<p class="hint">把【】里的内容换成你自己的产品和市场。</p>{rp}' if rp else ""))
    sec("pit", "注意事项", ul(c.get("pitfalls"), "pit") if c.get("pitfalls") else "")
    fq = "".join(f'<details><summary>{e(f.get("q"))}</summary><p>{e(f.get("a"))}</p></details>' for f in c.get("faq") or [])
    sec("faq", "常见问题", fq)
    toc_h = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in toc)
    # 同环节里先找同行业的，再按位置往后取，免得每页都推荐同样三个
    same = [x for x in CASES if x["stage"] == c["stage"]]
    k = same.index(c)
    near = same[k + 1:] + same[:k]
    rel = sorted(near, key=lambda x: not (x.get("industry") == c.get("industry") != "其他"))[:3]
    rel_h = "".join(card(x, base) for x in rel)
    guide_h = (f'<a class="guide-link" href="{base}guides/{c["stage"]}.html">{icon(st["icon"], "stage-ic")}<div><span>实践指南</span><b>{e(g["title"])}</b></div>{icon("arrow")}</a>'
               if g else "")
    run = (f'<a class="btn btn-dark" href="{e(c["share_url"])}" target="_blank" rel="noopener">在 Accio Work 里照着做</a>' if c.get("share_url") else "")
    src = (f'<a class="btn btn-line" href="{e(c["source_url"])}" target="_blank" rel="noopener">英文原文 {icon("ext")}</a>' if c.get("source_url") else "")
    body = f"""
<article class="wrap case">
  <nav class="crumb"><a href="{base}index.html">首页</a><i>/</i><a href="index.html">用户案例</a><i>/</i><a href="index.html?stage={c['stage']}">{e(st['short'])}</a></nav>
  <header class="case-h">
    <div class="tags">{tags(c)}</div>
    <h1>{e(c['title'])}</h1>
    <p class="lead">{e(c.get('summary'))}</p>
    <p class="meta">{' · '.join(meta)}</p>
    <div class="metrics">{metrics}</div>
    <div class="acts">{run}{src}<span class="credit" title="演示原型里先留位置，正式版接入内部数据后显示">用时和积分消耗：待接入</span></div>
  </header>
  <div class="case-g">
    <aside class="toc"><b>本页内容</b>{toc_h}</aside>
    <div class="case-m">
      {''.join(secs)}
      {guide_h}
    </div>
  </div>
</article>
<section class="sec sec-tint"><div class="wrap">
  <div class="sec-h"><h2>同环节的其他案例</h2><a class="more" href="index.html?stage={c['stage']}">全部{e(st['short'])}案例 {icon('arrow')}</a></div>
  <div class="grid">{rel_h}</div>
</div></section>
"""
    (OUT / "cases" / f"{c['slug']}.html").write_text(page(f"{c['title']}｜{SITE['name']}", body, base, "cases", c.get("summary", "")), encoding="utf-8")


# ---------- 实践指南 ----------
def build_guides_index():
    base = "../"
    items = ""
    for i, g in enumerate(GUIDES, 1):
        s = STAGES[g["stage"]]
        n = sum(1 for c in CASES if c["stage"] == g["stage"])
        items += (f'<a class="gcard" href="{g["stage"]}.html"><span class="gnum">{i:02d}</span>{icon(s["icon"], "stage-ic")}'
                  f'<div><span class="tag tag-st">{e(s["name"])}</span><h3>{e(g["title"])}</h3><p>{e(g.get("summary"))}</p>'
                  f'<span class="gmeta">{len(g.get("steps") or [])} 步 · {n} 个相关案例</span></div></a>')
    body = f"""
<section class="phead">
  <div class="wrap">
    <h1>实践指南</h1>
    <p>按国际站商家的日常工作分成 {len(GUIDES)} 篇。每篇讲清要准备什么、分几步、每步对 Accio Work 说什么。</p>
  </div>
</section>
<section class="wrap"><div class="glist">{items}</div></section>
"""
    (OUT / "guides" / "index.html").write_text(page(f"实践指南｜{SITE['name']}", body, base, "guides"), encoding="utf-8")


def build_guide(g):
    base = "../"
    s = STAGES[g["stage"]]
    steps = ""
    for i, x in enumerate(g.get("steps") or [], 1):
        tip = f'<p class="tip"><b>提醒</b>{e(x["tip"])}</p>' if x.get("tip") else ""
        steps += (f'<li class="step"><span class="num">{i}</span><div class="step-b"><h3>{e(x.get("title"))}</h3>'
                  f'<p>{e(x.get("what"))}</p>{prompt_box(x.get("prompt")) if x.get("prompt") else ""}{tip}</div></li>')
    rel = [BY_SLUG[x] for x in g.get("related_cases") or [] if x in BY_SLUG]
    if len(rel) < 3:
        rel += [c for c in CASES if c["stage"] == g["stage"] and c not in rel][:6 - len(rel)]
    idx = STAGE_ORDER.index(g["stage"])
    nxt = next((GUIDE_BY_STAGE[x] for x in STAGE_ORDER[idx + 1:] + STAGE_ORDER[:idx] if x in GUIDE_BY_STAGE), None)
    nxt_h = (f'<a class="guide-link" href="{nxt["stage"]}.html">{icon(STAGES[nxt["stage"]]["icon"], "stage-ic")}<div><span>下一篇</span><b>{e(nxt["title"])}</b></div>{icon("arrow")}</a>'
             if nxt and nxt is not g else "")
    body = f"""
<article class="wrap case">
  <nav class="crumb"><a href="{base}index.html">首页</a><i>/</i><a href="index.html">实践指南</a></nav>
  <header class="case-h">
    <div class="tags"><span class="tag tag-st">{e(s['name'])}</span></div>
    <h1>{e(g['title'])}</h1>
    <p class="lead">{e(g.get('summary'))}</p>
  </header>
  <div class="case-g">
    <aside class="toc"><b>本页内容</b><a href="#who">适合谁</a><a href="#prep">开始前准备</a><a href="#steps">操作步骤</a><a href="#pit">容易踩的坑</a><a href="#rel">相关案例</a></aside>
    <div class="case-m">
      <div class="two">
        <section class="blk" id="who"><h2>适合谁</h2>{ul(g.get('for_who'), 'check')}</section>
        <section class="blk" id="prep"><h2>开始前准备</h2>{ul(g.get('prepare'), 'check')}</section>
      </div>
      <section class="blk" id="steps"><h2>操作步骤</h2><p class="hint">提示词可以直接复制，把【】里的内容换成你自己的。</p><ol class="steps">{steps}</ol></section>
      <section class="blk" id="pit"><h2>容易踩的坑</h2>{ul(g.get('pitfalls'), 'pit')}</section>
      {nxt_h}
    </div>
  </div>
</article>
<section class="sec sec-tint" id="rel"><div class="wrap">
  <div class="sec-h"><h2>看看别人怎么做的</h2><a class="more" href="{base}cases/index.html?stage={g['stage']}">全部{e(s['short'])}案例 {icon('arrow')}</a></div>
  <div class="grid">{''.join(card(c, base) for c in rel[:6])}</div>
</div></section>
"""
    (OUT / "guides" / f"{g['stage']}.html").write_text(page(f"{g['title']}｜{SITE['name']}", body, base, "guides", g.get("summary", "")), encoding="utf-8")


# ---------- 新手入门 ----------
def build_start():
    base = ""
    st = SITE["start"]
    secs = ""
    for i, x in enumerate(st["sections"], 1):
        lk = x.get("link")
        lk_h = f'<a class="more" href="{e(lk["url"])}" target="_blank" rel="noopener">{e(lk["text"])} {icon("ext")}</a>' if lk else ""
        secs += f'<li class="step"><span class="num">{i}</span><div class="step-b"><h3>{e(x["title"])}</h3>{ul(x["items"], "check")}{lk_h}</div></li>'
    first = "".join(
        f'<a class="stage" href="guides/{g["stage"]}.html">{icon(STAGES[g["stage"]]["icon"], "stage-ic")}<div><h3>{e(g["title"])}</h3><p>{e(STAGES[g["stage"]]["name"])}</p></div></a>'
        for g in GUIDES)
    body = f"""
<section class="phead"><div class="wrap"><h1>{e(st['title'])}</h1><p>{e(st['summary'])}</p></div></section>
<section class="wrap narrow"><ol class="steps">{secs}</ol></section>
<section class="sec"><div class="wrap">
  <div class="sec-h"><h2>然后，挑一件手上的事开始</h2></div>
  <div class="stages">{first}</div>
</div></section>
"""
    (OUT / "start.html").write_text(page(f"{st['title']}｜{SITE['name']}", body, base, "start", st["summary"]), encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "cases").mkdir(parents=True)
    (OUT / "guides").mkdir()
    shutil.copytree(ASSETS, OUT / "assets")
    build_home(); build_cases_index(); build_guides_index(); build_start()
    for c in CASES:
        build_case(c)
    for g in GUIDES:
        build_guide(g)
    print(f"已生成：{len(CASES)} 个案例，{len(GUIDES)} 篇指南 → {OUT}")
    for w in warn:
        print("  注意：", w)


if __name__ == "__main__":
    main()
