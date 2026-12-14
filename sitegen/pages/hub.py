"""课程中心、文档、资讯、需求市场、合作。内容都在 content/hub.json。
需求市场和合作页的表单提交给后端（backend/），由 assets/js/forms.js 发送。"""
from ..content import BY_SLUG, GUIDES, HUB, SITE, STAGE_ORDER, STAGES, stage_total
from ..ui import box, e, icon, link, num, page, script, ul

PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'


def head(title, lead, acts=""):
    return f'<header class="head solo w"><div><h1>{e(title)}</h1><p class="lead">{e(lead)}</p>{f"<p class=acts>{acts}</p>" if acts else ""}</div></header>'


def sec_t(title, sub=""):
    return f'<div class="sec-t"><h2>{e(title)}</h2>{f"<p>{e(sub)}</p>" if sub else ""}</div>'


# 机器人会把看不见的输入框也填上，后端见到这一项有内容就丢掉
TRAP = '<label class="hp" aria-hidden="true">留空<input name="leave_blank" tabindex="-1" autocomplete="off"></label>'
SEND = '<p class="acts"><button class="btn" type="submit">提交</button><span class="post-msg" role="status"></span></p>'
APPLY_KINDS = ("案例共建", "服务商入驻", "课程和内容合作")     # 要和 backend/app/main.py 的 PARTNER_KINDS 对上


def video_count(g=None):
    return sum(len(s["videos"]) for x in HUB["courses"]["groups"] if g in (None, x) for s in x["sections"])


def courses():
    c = HUB["courses"]
    jump = "".join(f'<a href="#{g["id"]}">{e(g["name"])}<span>{video_count(g)}</span></a>' for g in c["groups"])
    body = head("课程中心", f"官方视频教程 {video_count()} 支，从装好软件到带团队一起用，大多一两分钟一支。") + f'<div class="w"><div class="tabs">{jump}</div></div>'
    for k, g in enumerate(c["groups"]):
        secs = ""
        for s in g["sections"]:
            cards = ""
            for v in s["videos"]:
                time = f'<i>{e(v["time"])}</i>' if v.get("time") else ""
                cards += (f'<a class="vid" href="{e(c["source"])}" target="_blank" rel="noopener"><span class="vcover v{k}">{PLAY}{time}</span>'
                          f'<b>{e(v["title"])}</b></a>')
            more = link(f'cases/index.html?stage={s["stage"]}', f'{e(STAGES[s["stage"]]["short"])}案例' + icon("arrow"), "go") if s.get("stage") else ""
            top = f'<div class="vsec-h"><h3>{e(s["name"])}</h3><p>{e(s.get("desc"))}</p>{more}</div>' if s.get("name") else ""
            secs += f'<div class="vsec">{top}<div class="vids">{cards}</div></div>'
        body += f'<section class="sec w" id="{g["id"]}">{sec_t(g["name"], g["desc"])}{secs}</section>'
    body += f'<p class="more">{link(c["source"], "去官网看全部视频" + icon("ext"), "btn lite", True)}</p>'
    return page(f"课程中心｜{SITE['name']}", body, "", "courses", "Accio Work 官方视频教程，按快速入门、功能教程、生意实战、企业协作分类。")


def docs():
    d = HUB["docs"]
    own = (link("start.html", f'<span>本站</span><b>新手入门：四步跑通第一个任务</b>{icon("arrow")}', "next")
           + link("guides/index.html", f'<span>本站</span><b>实践指南：{len(GUIDES)} 个环节各一篇</b>{icon("arrow")}', "next"))
    groups = ""
    for g in d["groups"]:
        items = "".join(f'<a href="{e(d["base"] + i["slug"])}" target="_blank" rel="noopener"><b>{e(i["title"])}</b><span>{e(i["desc"])}</span></a>' for i in g["items"])
        groups += f'<section class="box dgroup"><h2>{e(g["name"])}</h2><div class="dlist">{items}</div></section>'
    n = sum(len(g["items"]) for g in d["groups"])
    body = (head("文档", f"官方帮助文档 {n} 篇，按用到的先后排好。点开是官网原文。")
            + f'<div class="w"><div class="body wide"><div class="tiles two-col">{own}</div>{groups}'
            + f'<p class="more">{link(d["home"], "去官网帮助文档" + icon("ext"), "btn lite", True)}</p></div></div>')
    return page(f"文档｜{SITE['name']}", body, "", "docs", "Accio Work 官方帮助文档目录。")


def news():
    n = HUB["news"]
    ups = ""
    for u in n["updates"]:
        tags = "".join(f"<span>{e(t)}</span>" for t in u["tags"])
        ups += (f'<a class="box nitem" href="{e(u["url"])}" target="_blank" rel="noopener"><time datetime="{u["date"]}">{int(u["date"][5:7])} 月 {int(u["date"][8:])} 日</time>'
                f'<div><h3>{e(u["version"])} 版本更新</h3><p>{e(u["summary"])}</p><p class="tags">{tags}</p></div></a>')
    evs = "".join(f'<a class="box" href="{e(x["url"])}" target="_blank" rel="noopener"><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p><span class="go">{e(x["go"])}{icon("ext")}</span></a>' for x in n["events"])
    body = (head("资讯", "产品每周都在更新。这里挑出大版本，看新增了什么。")
            + f'<div class="w"><div class="body">'
            + f'<section class="sec first">{sec_t("活动")}<div class="two evs">{evs}</div></section>'
            + f'<section class="sec">{sec_t("产品更新")}<div class="nlist">{ups}</div>'
            + f'<p class="more">{link(n["changelog"], "全部更新日志" + icon("ext"), "btn lite", True)}</p></section></div></div>')
    return page(f"资讯｜{SITE['name']}", body, "", "news", "Accio Work 产品更新和活动。")


def market():
    needs = ""
    for x in HUB["market"]["needs"]:
        c = BY_SLUG[x["case"]]
        needs += (f'<a class="box need" data-st="{c["stage"]}" href="cases/{e(c["slug"])}.html"><p>{e(x["text"])}</p>'
                  f'<small>{e(STAGES[c["stage"]]["short"])} · {e(c.get("industry"))}</small><span class="go">看现成做法{icon("arrow")}</span></a>')
    tabs = '<button type="button" data-v="" aria-pressed="true">全部</button>' + "".join(
        f'<button type="button" data-v="{st}" aria-pressed="false">{e(STAGES[st]["short"])}</button>' for st in STAGE_ORDER)
    opts = "".join(f"<option>{e(STAGES[st]['short'])}</option>" for st in STAGE_ORDER) + "<option>其他</option>"
    acts = link("#post", "发布需求", "btn") + link("partners.html", "我能接需求", "btn lite")
    body = (head("需求市场", "说出你想让 Accio Work 帮你做的事。有现成做法的直接照着做，没有的交给服务商。", acts)
            + f'<section class="w"><div class="tabs" id="need-tabs" aria-label="业务环节">{tabs}</div>'
            + f'<p class="hint">下面是示例，取自案例库里的真实场景。</p><div class="needs" id="needs">{needs}</div></section>'
            + f'<section class="sec w" id="post">{sec_t("发布需求", "没找到现成做法？写下来，让服务商来接。")}'
            + '<form class="box post" id="post-form" data-api="/api/needs" data-ok="收到了，我们会尽快联系你。"><label>想做什么<textarea name="what" rows="4" required minlength="5" maxlength="1000" placeholder="比如：想把上个月的询盘按国家和产品分好类，每周一自动发我一份"></textarea></label>'
            + f'<div class="two"><label>环节<select name="stage">{opts}</select></label><label>平台<input name="plat" maxlength="60" placeholder="比如：阿里国际站"></label></div>'
            + '<label>怎么联系你<input name="contact" required minlength="3" maxlength="120" placeholder="旺旺、钉钉或邮箱，只有 Accio 运营能看到"></label>'
            + TRAP + SEND + '</form></section>')
    return page(f"需求市场｜{SITE['name']}", body, "", "market", "说出你想让 Accio Work 做的事，找现成做法或服务商。", script("", "market") + script("", "forms"))


def partners():
    p = HUB["partners"]
    f = p["fde"]
    stats = "".join(f"<div><dd>{e(v)}</dd><dt>{e(l)}</dt></div>" for v, l in f["stats"])
    ways = ""
    for w in p["ways"]:
        if w.get("url"):
            foot = link(w["url"], e(w["go"]) + icon("ext"), "go", True)
        elif w["title"] in APPLY_KINDS:
            foot = '<span class="soon">筹备中</span>' + f'<a class="go" href="#apply" data-kind="{e(w["title"])}">登记意向{icon("arrow")}</a>'
        else:
            foot = '<span class="soon">筹备中</span>' + link(p["contact"], "先联系我们" + icon("ext"), "go", True)
        ways += box(f'<span class="who">{e(w["who"])}</span><h3>{e(w["title"])}</h3><p>{e(w["text"])}</p>{ul(w["get"])}<p class="way-f">{foot}</p>', "way")
    body = (head("合作", "和 Accio Work 一起，把 AI 用进更多商家的生意里。")
            + f'<section class="end fde w"><h2>{e(f["title"])}</h2><p class="lead">{e(f["text"])}</p><dl class="fstats">{stats}</dl>'
            + f'<p class="acts">{link(f["apply"], "立即申请", "btn", True)}{link(f["more"], "了解计划", "btn lite", True)}</p></section>'
            + f'<section class="sec w">{sec_t("更多合作方式")}<div class="ways">{ways}</div></section>'
            + f'<section class="sec w" id="apply">{sec_t("登记合作意向", "留个联系方式，开放时第一时间找你。")}'
            + '<form class="box post" id="apply-form" data-api="/api/partners" data-ok="登记好了，开放时我们会联系你。">'
            + f'<div class="two"><label>合作方式<select name="kind">{"".join(f"<option>{e(x)}</option>" for x in APPLY_KINDS)}<option>其他</option></select></label>'
            + '<label>怎么称呼你<input name="name" required maxlength="40"></label></div>'
            + '<div class="two"><label>公司或店铺<input name="company" maxlength="80" placeholder="选填"></label>'
            + '<label>怎么联系你<input name="contact" required minlength="3" maxlength="120" placeholder="旺旺、钉钉或邮箱，只有 Accio 运营能看到"></label></div>'
            + '<label>想怎么合作<textarea name="detail" rows="3" maxlength="1000" placeholder="选填，比如：我们是做国际站代运营的，想接需求"></textarea></label>'
            + TRAP + SEND + '</form></section>')
    return page(f"合作｜{SITE['name']}", body, "", "partners", "品牌 AI 共建计划、案例共建、服务商入驻、课程合作、企业团队接入。", script("", "forms"))


def build():
    return {"courses.html": courses(), "docs.html": docs(), "news.html": news(), "market.html": market(), "partners.html": partners()}
