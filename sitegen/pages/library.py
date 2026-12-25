"""案例库列表页，以及它用的两份数据：all-cases.js（全部案例）、search.js（中文全文索引，搜索时才加载）。"""
import json
import shutil

from ..content import ALL_STAGES, CASES, OFF_DIR, OFFICIAL, OUT, ROLES, SITE, STAGE_ORDER, STAGE_SHORT, STAGES, scenes_of, take_turns
from ..scenes import REST
from ..ui import VER, card, e, first_metric, icon, num, page, script, small

PRE = "https://www.accio.com/wow/usecase-"
INDUSTRIES = "机械设备 五金工具 汽配 消费电子 家居家具 服装鞋包 珠宝饰品 美妆个护 宠物用品 运动户外 建材 包装印刷 食品饮料 医疗健康 礼品玩具 工业材料".split()
PLATFORMS = "阿里国际站 1688 亚马逊 独立站 TikTok 领英 邮件 WhatsApp 海关数据 谷歌".split()
NOT_SEARCHED = ("src", "slug", "source_url", "share_url", "images_hidden", "faq", "replay", "pitfalls", "updated")


def _texts(x):
    if isinstance(x, str):
        return [x]
    if isinstance(x, list):
        return [t for i in x for t in _texts(i)]
    if isinstance(x, dict):
        return [t for k, v in x.items() if k not in NOT_SEARCHED for t in _texts(v)]
    return []


def _search_texts(c):
    """第三批（Haiku 全量译的几千个）只索引标题、摘要、背景、成果和数字，不然索引有二十多 MB。"""
    if c.get("batch") != 3:
        return _texts(c)
    keep = ("title", "summary", "background", "output", "metrics", "industry", "platforms", "role", "agent")
    return _texts({k: c.get(k) for k in keep}) + [t.get("title", "") for t in c.get("takeaways") or []]


def _zh_row(c):
    pics = c.get("images") or []
    d = {"s": c["slug"], "f": 1, "t": c["title"], "d": c.get("summary", ""), "st": c["stage"], "sc": c["scene"], "ind": c.get("industry", ""),
         "pl": c.get("platforms") or [], "r": c.get("role", ""), "img": small(pics[0]["src"], 720) if pics else "", "m": list(first_metric(c))}
    if not pics:  # 没有图的，封面放一张小表，列其余几个数字
        d["ms"] = [[str(m.get("value", "")), str(m.get("label", ""))] for m in (c.get("metrics") or [])[1:4]]
    return d


def _en_row(o):
    d = {"s": o["s"], "t": o["t"] or o["e"], "st": o["st"]}
    if o["sc"]:
        d["sc"] = o["sc"]
    if o["t"]:
        d["e"] = o["e"]
    if o["h"] != f"{PRE}{o['s']}.html":
        d["h"] = o["h"]
    if o["ind"] and o["ind"] != "其他":
        d["ind"] = o["ind"]
    if o["pl"]:
        d["pl"] = o["pl"]
    if o["img"]:
        d["img"] = o["img"] if o["img"].startswith("http") else "../assets/" + o["img"]
    return d


def rows():
    """中文全文的排前面，其余各环节轮流排（有图的在前），“其他”放最后。"""
    zh = take_turns([[c for c in CASES if c["stage"] == st] for st in STAGE_ORDER])
    en = take_turns([sorted((o for o in OFFICIAL if o["st"] == st), key=lambda o: not o["img"]) for st in STAGE_ORDER])
    return [_zh_row(c) for c in zh] + [_en_row(o) for o in en + [o for o in OFFICIAL if o["st"] == "other"]]


def write_data(data):
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    idx = {c["slug"]: " ".join(_search_texts(c) + [STAGES[c["stage"]]["name"]]).lower() for c in CASES}
    (OUT / "assets/search.js").write_text(f"window.CASE_TEXT={dump(idx)};", encoding="utf-8")
    sc = {st: [[i, n] for i, n, _ in scenes_of(st)] for st in STAGE_ORDER}
    (OUT / "assets/all-cases.js").write_text(
        f"window.STAGE_NAMES={dump(STAGE_SHORT)};window.STAGE_SCENES={dump(sc)};window.ALL_CASES={dump(data)};", encoding="utf-8")
    used = {o["img"].split("/")[-1] for o in OFFICIAL if o["img"] and not o["img"].startswith("http")}
    (OUT / "assets/thumbs").mkdir(parents=True, exist_ok=True)
    for f in (OFF_DIR / "thumbs").glob("*"):
        if f.name in used:
            shutil.copy2(f, OUT / "assets/thumbs" / f.name)


def _select(name, label, order, have):
    opts = [x for x in order if x in have] + sorted(have - set(order))
    return (f'<select id="f-{name}" data-f="{name}" aria-label="{label}"><option value="">全部{label}</option>'
            + "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in opts) + "</select>")


def shelves(count):
    """精选：每个环节一排，有图的排前面；标题下面列这个环节的细分场景，点了直接进列表。"""
    out = ""
    for st in STAGE_ORDER:
        cs = sorted((c for c in CASES if c["stage"] == st), key=lambda c: not c.get("images"))[:4]
        subs = "".join(f'<a href="?stage={st}&amp;scene={i}" data-stage="{st}" data-scene="{i}">{e(n)}</a>' for i, n, _ in scenes_of(st) if i != REST[0])
        out += (f'<section class="shelf"><div class="shelf-h"><h2>{e(STAGES[st]["name"])}</h2>'
                f'<a class="go" href="?stage={st}" data-stage="{st}">全部 {num(count(st))} 个{icon("arrow")}</a></div>'
                f'<p class="subs">{subs}</p>'
                f'<div class="cards four trim3">{"".join(card(c, "../") for c in cs)}</div></section>')
    return out


def build():
    data = rows()
    write_data(data)
    count = lambda st: sum(d["st"] == st for d in data)
    stages = '<button type="button" data-v="pick">精选</button><button type="button" data-v="">全部</button>' + "".join(
        f'<button type="button" data-v="{st}">{STAGE_SHORT[st]}</button>' for st in ALL_STAGES if count(st))
    # 列了英文原文的案例时，分开写“全部案例”和“中文全文”；没列就只写一个数
    totals = (f'<div><dd>{num(len(data))}</dd><dt>全部案例</dt></div><div><dd>{len(CASES)}</dd><dt>中文全文</dt></div>' if OFFICIAL
              else f'<div><dd>{num(len(data))}</dd><dt>用户案例</dt></div>')
    n_scenes = sum(i != REST[0] for st in STAGE_ORDER for i, _, _ in scenes_of(st))
    body = f"""
<section class="lib-h w">
  <h1>用户案例</h1>
  <dl class="lstats">{totals}<div><dd>{len(STAGE_ORDER)}</dd><dt>业务环节</dt></div><div><dd>{n_scenes}</dd><dt>细分场景</dt></div></dl>
  <label class="ask"><input type="search" id="q" autocomplete="off" placeholder="搜产品、平台或要做的事" aria-label="搜关键词"><span>{icon('search')}</span></label>
  <div class="tabs" id="stages" aria-label="业务环节">{stages}</div>
  <div class="tabs subs" id="scenes" aria-label="细分场景" hidden></div>
</section>
<div class="w lib" id="lib">
  <div id="shelf">
    {shelves(count)}
    <p class="more"><button type="button" class="btn lite" id="show-all">看全部 {num(len(data))} 个案例</button></p>
  </div>
  <div id="browse" hidden>
    <div class="bar" id="filters">
      <p><b id="count">{num(len(data))}</b> 个案例</p>
      <button type="button" class="reset" id="reset" hidden>清空筛选</button>
      {_select('industry', '行业', INDUSTRIES, {d['ind'] for d in data if d.get('ind') and d['ind'] != '其他'})}
      {_select('plat', '平台', PLATFORMS, {p for d in data for p in d.get('pl') or []})}
      {_select('role', '身份', ROLES, {c['role'] for c in CASES})}
      <button type="button" class="switch" id="onlyzh" role="switch" aria-checked="false"{"" if OFFICIAL else " hidden"} title="{len(CASES)} 个案例有中文全文，其余打开英文原文"><i></i>只看中文全文</button>
    </div>
    <div class="cards four" id="grid"></div>
    <h2 class="sub" id="en-h" hidden>英文原文<span>点开是官方页面</span></h2>
    <div class="rows" id="rows"></div>
    <nav class="pager" id="pager" aria-label="翻页"></nav>
    <p class="empty" id="empty" hidden>没有符合条件的案例，换个词或清空筛选试试。</p>
  </div>
  <noscript><p class="empty">筛选和搜索需要打开浏览器的 JavaScript。</p></noscript>
</div>
"""
    scripts = f'<script src="../assets/all-cases.js?v={VER}" defer></script>{script("../", "library")}'
    return {"cases/index.html": page(f"用户案例｜{SITE['name']}", body, "../", "cases", scripts=scripts)}
