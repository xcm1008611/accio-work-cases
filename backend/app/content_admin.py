"""后台的内容页：案例、指南、栏目的列表和编辑，发布，预览。"""
import json

from fastapi import Request
from fastapi.responses import FileResponse

from . import content
from .content import HUB_PAGE, Invalid, TYPE_NAME

PER_PAGE = 30
LIST_TYPES = ("case", "guide", "hub")


def register(app, x):
    cfg, db, Denied = x.cfg, x.db, x.Denied

    def stages_of(c):
        return [(s["id"], s["name"]) for s in content.load_site(c).get("stages") or []]

    def editor_cfg(c, ctype, new=False):
        site = content.load_site(c)
        return json.dumps({
            "labels": content.LABELS, "templates": content.TEMPLATES,
            "enums": {"stage": [[s["id"], s["name"]] for s in site.get("stages") or []], "role": [[r, r] for r in site.get("roles") or []]},
            "readonly": [] if new else {"case": ["slug"], "guide": ["stage"]}.get(ctype, []),
            "open": ctype != "case",
            "order": content.CASE_ORDER if ctype == "case" else [],
        }, ensure_ascii=False)

    def pretty(data):
        return json.dumps(data, ensure_ascii=False, indent=2)

    def get_doc(c, ctype, doc_id, me):
        d = c.execute("SELECT d.*, a.name AS by_name, a.username AS by_user FROM docs d LEFT JOIN admins a ON a.id=d.updated_by "
                      "WHERE d.id=? AND d.type=?", (doc_id, ctype)).fetchone()
        if not d:
            raise Denied("没有这条内容")
        if ctype == "site" and me["role"] != "owner":
            raise Denied("只有管理员能改网站设置")
        return d

    def page_of(d):
        return {"case": f"cases/{d['slug']}.html", "guide": f"guides/{d['slug']}.html", "site": "index.html"}.get(d["type"]) or HUB_PAGE[d["slug"]]

    def name(me):
        return me["name"] or me["username"]

    # ---------- 列表 ----------
    @app.get("/admin/content/{ctype}")
    def doc_list(request: Request, ctype: str, q: str = "", stage: str = "", status: str = "", changed: str = "", page: int = 1):
        me = x.need_login(request)
        if ctype not in LIST_TYPES:
            raise Denied("没有这个页面")
        types = ["hub"] + (["site"] if me["role"] == "owner" else []) if ctype == "hub" else [ctype]
        conds, args = [f"d.type IN ({','.join('?' * len(types))})"], list(types)
        q, page = q.strip()[:60], max(1, page)
        with db() as c:
            done = content.published_rev(c)
            if q:
                like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
                conds.append("(d.title LIKE ? ESCAPE '\\' OR d.slug LIKE ? ESCAPE '\\')")
                args += [like, like]
            if stage:
                conds.append("d.stage=?")
                args.append(stage)
            if status in ("on", "off"):
                conds.append("d.status=?")
                args.append(status)
            if changed:
                conds.append("d.rev>?")
                args.append(done)
            where = " WHERE " + " AND ".join(conds)
            total = c.execute(f"SELECT COUNT(*) FROM docs d{where}", args).fetchone()[0]
            rows = c.execute("SELECT d.id, d.type, d.slug, d.title, d.stage, d.status, d.rev, d.updated_at, a.name AS by_name, a.username AS by_user "
                             f"FROM docs d LEFT JOIN admins a ON a.id=d.updated_by{where} "
                             "ORDER BY d.type DESC, d.updated_at DESC, d.id LIMIT ? OFFSET ?", (*args, PER_PAGE, (page - 1) * PER_PAGE)).fetchall()
            off = c.execute("SELECT COUNT(*) FROM docs WHERE type='case' AND status='off'").fetchone()[0]
            stages = stages_of(c)
        return x.render(request, "docs.html", me, tab=ctype, ctype=ctype, rows=rows, total=total, q=q, stage=stage, status=status,
                        changed=changed, page=page, pages=max(1, -(-total // PER_PAGE)), stages=stages, stage_name=dict(stages),
                        done=done, off=off, TYPE_NAME=TYPE_NAME)

    # ---------- 新建案例 ----------
    def new_view(request, me, data_text, errors=(), status_code=200):
        with db() as c:
            ecfg = editor_cfg(c, "case", new=True)
        return x.render(request, "doc.html", me, status_code, tab="case", ctype="case", d=None, data_text=data_text, ecfg=ecfg,
                        errors=errors, versions=[], TYPE_NAME=TYPE_NAME)

    @app.get("/admin/content/case/new")
    def case_new(request: Request):
        return new_view(request, x.need_login(request), pretty(content.NEW_CASE))

    @app.post("/admin/content/case/new")
    async def case_create(request: Request):
        me = x.need_login(request)
        form = await x.posted(request, me)
        text = str(form.get("data", ""))
        try:
            data = json.loads(text)
            slug = str(data.get("slug", "")).strip() if isinstance(data, dict) else ""
            with db() as c:
                if c.execute("SELECT 1 FROM docs WHERE type='case' AND slug=?", (slug,)).fetchone():
                    raise Invalid("这个网址名已经有案例在用了")
                doc_id, _ = content.save(c, me, "case", slug, data, "off" if form.get("status") == "off" else "on")
                x.log(c, me, "新建案例", f"doc:{doc_id}", str(data.get("title", "")))
        except ValueError:
            return new_view(request, me, text, ["内容的格式不对，没法保存"], 400)
        except Invalid as e:
            return new_view(request, me, text, e.errors, 400)
        return x.go(f"/admin/content/case/{doc_id}?ok=1")

    # ---------- 编辑 ----------
    def edit_view(request, me, d, data_text=None, errors=(), status_code=200, **more):
        with db() as c:
            ecfg = editor_cfg(c, d["type"])
            versions = c.execute("SELECT id, at, admin_name, note, status FROM doc_versions WHERE doc_id=? ORDER BY id DESC LIMIT 15", (d["id"],)).fetchall()
            unpublished = d["rev"] > content.published_rev(c)
        return x.render(request, "doc.html", me, status_code, tab="hub" if d["type"] == "site" else d["type"], ctype=d["type"], d=d,
                        data_text=data_text if data_text is not None else pretty(json.loads(d["data"])), ecfg=ecfg, errors=errors,
                        versions=versions, unpublished=unpublished, page=page_of(d), TYPE_NAME=TYPE_NAME, **more)

    @app.get("/admin/content/{ctype}/{doc_id:int}")
    def doc_edit(request: Request, ctype: str, doc_id: int, ok: str = ""):
        me = x.need_login(request)
        with db() as c:
            d = get_doc(c, ctype, doc_id, me)
        return edit_view(request, me, d, ok=ok)

    @app.post("/admin/content/{ctype}/{doc_id:int}")
    async def doc_save(request: Request, ctype: str, doc_id: int):
        me = x.need_login(request)
        form = await x.posted(request, me)
        text = str(form.get("data", ""))
        with db() as c:
            d = get_doc(c, ctype, doc_id, me)
        try:
            data = json.loads(text)
            with db() as c:
                _, did = content.save(c, me, ctype, d["slug"], data, "off" if form.get("status") == "off" else "on")
                if did:
                    x.log(c, me, "改" + TYPE_NAME[ctype], f"doc:{doc_id}", d["title"])
        except ValueError:
            return edit_view(request, me, d, text, ["内容的格式不对，没法保存"], 400)
        except Invalid as e:
            return edit_view(request, me, d, text, e.errors, 400)
        if form.get("act") == "preview":
            ok, log = content.publish(cfg, "preview", name(me))
            if not ok:
                return edit_view(request, me, d, None, ["已保存，但预览没生成出来：" + log[-400:]], 400)
            return x.go("/admin/preview/" + page_of(d))
        return x.go(f"/admin/content/{ctype}/{doc_id}?ok=1")

    @app.post("/admin/content/{ctype}/{doc_id:int}/restore")
    async def doc_restore(request: Request, ctype: str, doc_id: int):
        me = x.need_login(request)
        form = await x.posted(request, me)
        with db() as c:
            d = get_doc(c, ctype, doc_id, me)
            vid = str(form.get("version", ""))
            v = c.execute("SELECT * FROM doc_versions WHERE id=? AND doc_id=?", (int(vid) if vid.isdigit() else 0, doc_id)).fetchone()
        if not v:
            raise Denied("没有这个历史版本")
        try:
            with db() as c:
                _, did = content.save(c, me, ctype, d["slug"], json.loads(v["data"]), v["status"], "恢复历史版本前")
                if did:
                    x.log(c, me, "恢复历史版本", f"doc:{doc_id}", d["title"])
        except Invalid as e:
            return edit_view(request, me, d, None, ["恢复不了："] + e.errors, 400)
        return x.go(f"/admin/content/{ctype}/{doc_id}?ok=1")

    # ---------- 发布 ----------
    def publish_view(request, me, status_code=200, **more):
        with db() as c:
            done = content.published_rev(c)
            rows = c.execute("SELECT d.id, d.type, d.slug, d.title, d.status, d.updated_at, a.name AS by_name, a.username AS by_user "
                             "FROM docs d LEFT JOIN admins a ON a.id=d.updated_by WHERE d.rev>? ORDER BY d.updated_at DESC LIMIT 200", (done,)).fetchall()
            history = c.execute("SELECT * FROM publishes WHERE kind<>'preview' ORDER BY id DESC LIMIT 8").fetchall()
            problems = content.cross_problems(c)
        return x.render(request, "publish.html", me, status_code, tab="publish", rows=rows, history=history, problems=problems,
                        has_preview=(cfg.preview / "index.html").exists(), TYPE_NAME=TYPE_NAME, **more)

    @app.get("/admin/publish")
    def publish_page(request: Request, ok: str = ""):
        return publish_view(request, x.need_login(request), ok=ok)

    @app.post("/admin/publish")
    async def publish_run(request: Request):
        me = x.need_login(request)
        form = await x.posted(request, me)
        kind = "preview" if form.get("act") == "preview" else "publish"
        ok, log = content.publish(cfg, kind, name(me))
        if kind == "publish":
            with db() as c:
                x.log(c, me, "发布" if ok else "发布失败", "publish", log[-200:])
        if not ok:
            return publish_view(request, me, 400, error=log)
        return x.go("/admin/preview/index.html" if kind == "preview" else "/admin/publish?ok=1")

    # ---------- 预览：登录后才能看的另一份页面 ----------
    @app.get("/admin/preview/{path:path}")
    def preview(request: Request, path: str):
        x.need_login(request)
        base = cfg.preview.resolve()
        f = (base / (path or "index.html")).resolve()
        if f.is_dir():
            f = f / "index.html"
        if not f.is_relative_to(base) or not f.is_file():
            raise Denied("预览里没有这个页面，先点一次“预览”")
        return FileResponse(f)
