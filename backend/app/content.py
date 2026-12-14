"""内容进库之后的几件事：从文件导入、保存时检查、导出、生成页面并替换线上那份。

库是准的。点“发布”时把库里的内容导出成 content/ 那种文件，交给项目根目录的 build.py 生成到一个新目录，
成功了再整体换上去；失败就什么都不动。发布成功后顺手把导出的文件写回 content/，两边保持一致。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from .db import now, open_db

HUB_PARTS = [("courses", "课程中心"), ("docs", "文档"), ("news", "资讯"), ("market", "需求示例"), ("partners", "合作")]
HUB_NAME = dict(HUB_PARTS)
HUB_PAGE = {"courses": "courses.html", "docs": "docs.html", "news": "news.html", "market": "market.html", "partners": "partners.html"}
TYPE_NAME = {"case": "案例", "guide": "指南", "hub": "栏目", "site": "网站设置"}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{2,139}")
LOCK = threading.Lock()

S = str
TABLE = {"head": [S], "rows": [[S]]}
CASE = {
    "title": S, "summary": S, "stage": S, "role": S, "industry": S, "agent": S, "background": S, "output": S,
    "source_url": S, "share_url": S, "updated": S, "platforms": [S], "before": [S], "after": [S], "pitfalls": [S],
    "metrics": [{"value": S, "label": S}], "steps": [{"prompt": S, "result": S, "table": ("可空", TABLE)}],
    "takeaways": [{"title": S, "text": S}], "replay": [{"prompt": S, "note": S}], "faq": [{"q": S, "a": S}],
    "images": [{"src": S, "alt": S}], "images_hidden": [{"src": S, "alt": S}],
}
CASE_NEED = ("title", "summary", "stage", "role", "industry", "steps")
GUIDE = {"stage": S, "title": S, "summary": S, "for_who": [S], "prepare": [S], "pitfalls": [S], "related_cases": [S],
         "steps": [{"title": S, "what": S, "prompt": S, "tip": S}]}
HUB = {
    "courses": {"groups": [{"id": S, "name": S, "desc": S, "sections": [{"name": S, "videos": [{"title": S, "time": S}]}]}]},
    "docs": {"base": S, "home": S, "groups": [{"name": S, "items": [{"title": S, "slug": S, "desc": S}]}]},
    "news": {"changelog": S, "updates": [{"version": S, "date": S, "summary": S, "tags": [S], "url": S}],
             "events": [{"title": S, "text": S, "url": S, "go": S}]},
    "market": {"needs": [{"text": S, "case": S}]},
    "partners": {"fde": {"title": S, "text": S, "stats": [[S]], "apply": S, "more": S},
                 "ways": [{"title": S, "who": S, "text": S, "get": [S]}], "contact": S},
}
SITE = {"name": S, "tagline": S, "hero_title": S, "hero_sub": S, "download_url": S, "roles": [S], "featured": [S],
        "stages": [{"id": S, "name": S, "short": S, "desc": S, "icon": S}]}


class Invalid(Exception):
    def __init__(self, errors):
        self.errors = errors if isinstance(errors, list) else [errors]


# ---------- 检查 ----------
def _shape(v, want, where, errs):
    """按上面那种写法检查类型；没写到的字段不管。"""
    if len(errs) >= 8:
        return
    if isinstance(want, tuple):                      # ("可空", 形状)
        if v is not None:
            _shape(v, want[1], where, errs)
    elif want is S:
        if not isinstance(v, str):
            errs.append(f"{where} 应该是文字")
    elif isinstance(want, list):
        if not isinstance(v, list):
            errs.append(f"{where} 应该是一组内容")
        else:
            for i, x in enumerate(v):
                _shape(x, want[0], f"{where} 第 {i + 1} 条", errs)
    elif isinstance(want, dict):
        if not isinstance(v, dict):
            errs.append(f"{where} 的格式不对")
        else:
            for k, w in want.items():
                if k in v:
                    _shape(v[k], w, f"{where}{'的 ' if where else ''}{LABELS.get(k, k)}", errs)


def validate(kind, slug, data, site):
    """返回问题列表，空的就是没问题。site 是网站设置（要用里面的环节和身份名单）。"""
    if not isinstance(data, dict):
        return ["内容的格式不对"]
    errs = []
    stages = [s.get("id") for s in site.get("stages") or [] if isinstance(s, dict)]
    if kind == "case":
        _shape(data, CASE, "", errs)
        if not SLUG.fullmatch(slug or ""):
            errs.append("网址名只能用小写字母、数字和短横线，3 到 140 位")
        if data.get("slug") != slug:
            errs.append("网址名不能改")
        errs += [f"「{LABELS[k]}」不能空" for k in CASE_NEED if not data.get(k)]
        if data.get("stage") and data["stage"] not in stages:
            errs.append("环节不在名单里")
        if data.get("role") and data["role"] not in (site.get("roles") or []):
            errs.append("身份不在名单里")
        for k in ("images", "images_hidden"):
            for i in data.get(k) or []:
                if isinstance(i, dict) and not str(i.get("src", "")).startswith("https://"):
                    errs.append(f"{LABELS[k]}里的图片地址要以 https:// 开头")
                    break
        for n, s in enumerate(data.get("steps") or [], 1):
            t = s.get("table") if isinstance(s, dict) else None
            if isinstance(t, dict) and any(isinstance(r, list) and len(r) != len(t.get("head") or []) for r in t.get("rows") or []):
                errs.append(f"第 {n} 步的表格有的行和表头列数不一样")
    elif kind == "guide":
        _shape(data, GUIDE, "", errs)
        if data.get("stage") != slug or slug not in stages:
            errs.append("指南的环节不能改")
        errs += [f"「{LABELS[k]}」不能空" for k in ("title", "steps") if not data.get(k)]
    elif kind == "hub":
        if slug not in HUB:
            errs.append("没有这个栏目")
        else:
            _shape(data, HUB[slug], "", errs)
            errs += [f"缺少「{LABELS.get(k, k)}」" for k in HUB[slug] if k not in data]
    elif kind == "site":
        _shape(data, SITE, "", errs)
        errs += [f"缺少「{LABELS.get(k, k)}」" for k in ("name", "stages", "roles", "featured") if not data.get(k)]
        if len(set(stages)) != len(stages) or not all(stages):
            errs.append("环节的 id 不能空也不能重复")
    else:
        errs.append("不认识的内容类型")
    return errs


def load_site(c):
    r = c.execute("SELECT data FROM docs WHERE type='site'").fetchone()
    return json.loads(r["data"]) if r else {}


def cross_problems(c):
    """各处互相引用的地方对不对得上。对不上的话生成会直接出错，所以保存和发布前都查一遍。"""
    cases = {r["slug"]: r for r in c.execute("SELECT slug, title, status, stage FROM docs WHERE type='case'")}
    site = load_site(c)

    def bad(slug):
        r = cases.get(slug)
        return None if r and r["status"] == "on" else (f"「{r['title']}」已下线" if r else f"「{slug}」不存在")

    out = []
    for s in site.get("featured") or []:
        if bad(s):
            out.append(f"首页精选用到的案例{bad(s)}")
    for st, d in (site.get("demo") or {}).items():
        if isinstance(d, dict) and bad(d.get("slug")):
            out.append(f"首页演示区用到的案例{bad(d.get('slug'))}")
    m = c.execute("SELECT data FROM docs WHERE type='hub' AND slug='market'").fetchone()
    for n in (json.loads(m["data"]).get("needs") or []) if m else []:
        if bad(n.get("case")):
            out.append(f"需求示例「{n.get('text', '')[:16]}」对应的案例{bad(n.get('case'))}")
    stages = {s.get("id") for s in site.get("stages") or []}
    for r in cases.values():
        if r["status"] == "on" and r["stage"] not in stages:
            out.append(f"案例「{r['title']}」的环节不在网站设置的名单里")
            break
    return out[:8]


# ---------- 存 ----------
def meta(kind, slug, data):
    if kind == "hub":
        return HUB_NAME.get(slug, slug), ""
    if kind == "site":
        return "网站设置", ""
    return str(data.get("title") or slug), str(data.get("stage") or "")


def next_rev(c):
    return c.execute("SELECT COALESCE(MAX(rev),0)+1 FROM docs").fetchone()[0]


def published_rev(c):
    return c.execute("SELECT COALESCE(MAX(rev),0) FROM publishes WHERE ok=1 AND kind IN ('publish','import')").fetchone()[0]


def save(c, me, kind, slug, data, status="on", note="", check=True, rev=None):
    """新建或更新一条内容，旧的那版存进历史。没变化返回 (id, False)。有问题抛 Invalid，调用方的事务会整个回滚。"""
    if check:
        errs = validate(kind, slug, data, data if kind == "site" else load_site(c))
        if errs:
            raise Invalid(errs)
    status = "off" if status == "off" and kind == "case" else "on"
    title, stage = meta(kind, slug, data)
    text, t, who = json.dumps(data, ensure_ascii=False, separators=(",", ":")), now(), me["id"] if me else None
    old = c.execute("SELECT d.*, a.name AS by_name, a.username AS by_user FROM docs d LEFT JOIN admins a ON a.id=d.updated_by "
                    "WHERE d.type=? AND d.slug=?", (kind, slug)).fetchone()
    if old and old["status"] == status and json.loads(old["data"]) == data:
        return old["id"], False
    rev = rev or next_rev(c)
    if old:
        c.execute("INSERT INTO doc_versions(doc_id,at,admin_name,note,status,data) VALUES(?,?,?,?,?,?)",
                  (old["id"], old["updated_at"], old["by_name"] or old["by_user"] or "导入", note, old["status"], old["data"]))
        c.execute("UPDATE docs SET title=?, stage=?, status=?, data=?, rev=?, updated_at=?, updated_by=? WHERE id=?",
                  (title, stage, status, text, rev, t, who, old["id"]))
        doc_id = old["id"]
    else:
        doc_id = c.execute("INSERT INTO docs(type,slug,title,stage,status,data,rev,created_at,updated_at,updated_by) VALUES(?,?,?,?,?,?,?,?,?,?)",
                           (kind, slug, title, stage, status, text, rev, t, t, who)).lastrowid
    if check:
        probs = cross_problems(c)
        if probs:
            raise Invalid(probs)
    return doc_id, True


# ---------- 文件 ⇄ 库 ----------
def read_files(content_dir):
    """content/ 里归后台管的那些文件 → [(类型, 名字, 内容)]。"""
    d, out = Path(content_dir), []
    out.append(("site", "site", json.loads((d / "site.json").read_text(encoding="utf-8"))))
    hub = json.loads((d / "hub.json").read_text(encoding="utf-8"))
    out += [("hub", k, hub[k]) for k, _ in HUB_PARTS if k in hub]
    for p in sorted((d / "guides").glob("*.json")):
        g = json.loads(p.read_text(encoding="utf-8"))
        out.append(("guide", g.get("stage") or p.stem, g))
    for p in sorted((d / "cases").glob("*.json")):
        x = json.loads(p.read_text(encoding="utf-8"))
        out.append(("case", x.get("slug") or p.stem, x))
    return out


def import_files(db_path, content_dir):
    """把文件里的内容收进库：库里没有的加上，不一样的以文件为准（旧的进历史）。导入完算作已发布。"""
    items = read_files(content_dir)
    added = changed = 0
    with open_db(db_path) as c:
        rev = next_rev(c)
        for kind, slug, data in items:
            exists = c.execute("SELECT status FROM docs WHERE type=? AND slug=?", (kind, slug)).fetchone()
            _, did = save(c, None, kind, slug, data, exists["status"] if exists else "on", "从文件导入", check=False, rev=rev)
            added += did and not exists
            changed += bool(did and exists)
        probs = cross_problems(c)
        c.execute("INSERT INTO publishes(at,admin_name,kind,ok,rev,log) VALUES(?,?,?,?,?,?)",
                  (now(), "", "import", 1, c.execute("SELECT COALESCE(MAX(rev),0) FROM docs").fetchone()[0],
                   f"从文件导入：新加 {added}，更新 {changed}" + ("；注意：" + "；".join(probs) if probs else "")))
    return added, changed, probs


def snapshot(c):
    """库里现在的内容 → ({相对路径: 内容}, 最大的 rev, 下线案例的网址名)。"""
    files, hub, off, rev = {}, {}, [], 0
    for r in c.execute("SELECT type, slug, status, data, rev FROM docs"):
        rev = max(rev, r["rev"])
        if r["type"] == "case" and r["status"] != "on":
            off.append(r["slug"])
            continue
        data = json.loads(r["data"])
        if r["type"] == "case":
            files[f"cases/{r['slug']}.json"] = data
        elif r["type"] == "guide":
            files[f"guides/{r['slug']}.json"] = data
        elif r["type"] == "hub":
            hub[r["slug"]] = data
        elif r["type"] == "site":
            files["site.json"] = data
    files["hub.json"] = {k: hub[k] for k, _ in HUB_PARTS if k in hub}
    return files, rev, off


def _text(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def write_tree(files, dest):
    for rel, obj in files.items():
        p = Path(dest) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(_text(obj), encoding="utf-8")


def mirror(files, off, content_dir):
    """发布成功后把内容写回 content/：只动有变化的文件；下线的案例把文件拿掉。"""
    d, n = Path(content_dir), 0
    for rel, obj in files.items():
        p = d / rel
        try:
            same = p.exists() and json.loads(p.read_text(encoding="utf-8")) == obj
        except ValueError:
            same = False
        if not same:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(_text(obj), encoding="utf-8")
            n += 1
    for slug in off:
        p = d / "cases" / f"{slug}.json"
        if p.exists():
            p.unlink()
            n += 1
    return n


# ---------- 生成并替换 ----------
def run_build(root, content_dir, out_dir, timeout=300):
    env = {**os.environ, "ACCIO_CONTENT": str(content_dir), "ACCIO_OUT": str(out_dir), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        p = subprocess.run([sys.executable, "-B", str(Path(root) / "build.py")], cwd=str(root), env=env,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "生成超时了"
    log = (p.stdout + p.stderr).strip()
    ok = p.returncode == 0 and (Path(out_dir) / "index.html").exists()
    if ok:                                                  # 成功时只留一句“生成了多少”，不带本机路径
        log = re.sub(r"\s*(→|->).*$", "", log.splitlines()[-1]) if log else "已生成"
    return ok, log[-3000:]


def swap(target, new):
    """新目录整体换上去；换的一瞬间之外，访客看到的要么全是旧的要么全是新的。"""
    target, old = Path(target), Path(str(target) + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if target.exists():
        target.rename(old)
    Path(new).rename(target)
    shutil.rmtree(old, ignore_errors=True)


def publish(cfg, kind, who=""):
    """kind 是 publish（换线上那份）或 preview（只生成到预览目录）。返回 (成没成, 说明)。"""
    if not LOCK.acquire(timeout=300):
        return False, "上一次生成还没结束，稍后再试"
    try:
        with open_db(cfg.db_path) as c:
            probs = cross_problems(c)
            files, rev, off = snapshot(c)
        if probs:
            ok, log = False, "\n".join(probs)
        elif "site.json" not in files or not any(k.startswith("cases/") for k in files):
            ok, log = False, "库里还没有内容"
        else:
            work = Path(cfg.data) / "build"
            shutil.rmtree(work, ignore_errors=True)
            write_tree(files, work / "content")
            official = Path(cfg.content_dir) / "official" if cfg.content_dir else None
            if official and official.exists():
                os.symlink(official, work / "content" / "official")
            target = Path(cfg.site if kind == "publish" else cfg.preview)
            new = Path(str(target) + ".new")
            shutil.rmtree(new, ignore_errors=True)
            target.parent.mkdir(parents=True, exist_ok=True)
            ok, log = run_build(cfg.root, work / "content", new)
            if ok:
                swap(target, new)
                if kind == "publish" and cfg.content_dir:
                    mirror(files, off, cfg.content_dir)
            else:
                shutil.rmtree(new, ignore_errors=True)
            shutil.rmtree(work, ignore_errors=True)
        with open_db(cfg.db_path) as c:
            c.execute("INSERT INTO publishes(at,admin_name,kind,ok,rev,log) VALUES(?,?,?,?,?,?)", (now(), who, kind, int(ok), rev, log))
        return ok, log
    finally:
        LOCK.release()


# ---------- 编辑页用的：字段的中文名、新加一条时的空模板 ----------
LABELS = {
    "slug": "网址名", "stage": "环节", "title": "标题", "summary": "摘要", "role": "身份", "industry": "行业", "platforms": "平台",
    "agent": "用到的专家", "metrics": "关键数字", "value": "数值", "label": "说明", "background": "背景", "before": "之前", "after": "之后",
    "steps": "步骤", "prompt": "提示词", "result": "结果", "table": "表格", "head": "表头", "rows": "行", "output": "成果",
    "images": "配图", "images_hidden": "隐藏的配图", "src": "图片地址", "alt": "图片说明", "reason": "隐藏原因",
    "takeaways": "要点", "text": "内容", "replay": "照着做", "note": "备注", "pitfalls": "容易踩的坑", "faq": "常见问题", "q": "问", "a": "答",
    "source_url": "英文原文地址", "share_url": "“照着做”的链接", "updated": "原文更新日期", "prompt_count": "对话轮数", "batch": "批次", "scene": "细分场景",
    "for_who": "适合谁", "prepare": "先准备", "what": "做什么", "tip": "小提示", "related_cases": "相关案例（网址名）",
    "source": "来源地址", "groups": "分组", "id": "编号（别改）", "name": "名称", "desc": "简介", "sections": "小节", "videos": "视频", "time": "时长",
    "url": "链接", "base": "文档地址前缀", "home": "文档首页地址", "items": "条目", "changelog": "更新日志地址", "updates": "版本更新",
    "version": "版本号", "date": "日期", "tags": "标签", "events": "活动", "go": "按钮文字", "needs": "需求示例", "case": "对应案例（网址名）",
    "fde": "品牌共建计划", "stats": "数字", "apply": "申请地址", "more": "了解更多的地址", "ways": "合作方式", "who": "面向谁", "get": "能得到什么",
    "contact": "联系地址", "tagline": "一句话介绍", "hero_title": "首页大标题", "hero_sub": "首页副标题", "download_url": "下载地址",
    "official_cases_url": "官方英文案例库地址", "official_cases_count": "官方案例数", "english_cases": "列出只有英文的案例",
    "help_url": "帮助中心地址", "agents_url": "官方智能体地址", "pricing_url": "套餐价格地址", "stages": "业务环节", "short": "短名",
    "icon": "图标", "roles": "身份名单", "featured": "首页精选（案例网址名）", "stories": "用户故事", "face": "头像地址", "start": "新手入门",
    "link": "链接按钮", "demo": "首页演示区", "step": "用第几步", "demo_first": "演示区先显示哪个环节", "featured_metric": "精选案例用第几个数字",
    "featured_image": "精选案例用第几张图",
}
TEMPLATES = {
    "metrics": {"value": "", "label": ""}, "steps": {"prompt": "", "result": "", "table": None}, "images": {"src": "", "alt": ""},
    "images_hidden": {"src": "", "alt": "", "reason": ""}, "takeaways": {"title": "", "text": ""}, "replay": {"prompt": "", "note": ""},
    "faq": {"q": "", "a": ""}, "updates": {"version": "", "date": "", "summary": "", "tags": [], "url": ""},
    "events": {"title": "", "text": "", "url": "", "go": ""}, "needs": {"text": "", "case": ""}, "videos": {"title": "", "time": ""},
    "items": {"title": "", "slug": "", "desc": ""}, "ways": {"title": "", "who": "", "text": "", "get": []},
    "groups": {"name": "", "items": []}, "sections": {"name": "", "videos": []}, "stats": ["", ""],
    "stories": {"name": "", "role": "", "stage": "", "text": "", "face": ""},
}
# 案例编辑页上字段的先后（文件里的顺序是抓取时留下的，不顺手）；没列到的排在最后
CASE_ORDER = ["title", "summary", "stage", "role", "industry", "agent", "platforms", "metrics", "background", "before", "after", "steps",
              "output", "images", "images_hidden", "takeaways", "replay", "pitfalls", "faq"]
NEW_CASE = {
    "slug": "", "stage": "", "title": "", "summary": "", "role": "", "industry": "", "platforms": [], "agent": "",
    "metrics": [{"value": "", "label": ""}], "background": "", "before": [""], "after": [""],
    "steps": [{"prompt": "", "result": "", "table": None}], "output": "", "images": [], "images_hidden": [],
    "takeaways": [{"title": "", "text": ""}], "replay": [{"prompt": "", "note": ""}], "pitfalls": [""], "faq": [{"q": "", "a": ""}],
    "source_url": "", "share_url": "", "updated": "", "prompt_count": 1,
}
