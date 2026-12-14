"""接口和运营后台。

访客：POST /api/needs（发布需求）、POST /api/partners（登记合作意向）。
运营：/admin/ 下的页面，要登录。
本机调试时顺带把生成好的页面也发出去（设了 ACCIO_SITE 才发）；上线后页面由 nginx 直接给。
"""
import csv
import hmac
import io
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import content, content_admin, security
from .db import migrate, now, open_db

HERE = Path(__file__).parent
COOKIE = "accio_admin"
SESSION_HOURS = 12
PER_PAGE = 30
MAX_BODY = 8 * 1024
TZ = ZoneInfo("Asia/Shanghai")

STAGE_NAMES = ["选品调研", "发品优化", "图片视频", "询盘客户", "诊断广告", "站外获客", "货源供应", "其他"]
PARTNER_KINDS = ["案例共建", "服务商入驻", "课程和内容合作", "其他"]
STATUSES = [("new", "待处理"), ("doing", "跟进中"), ("done", "已完成"), ("spam", "垃圾")]
STATUS_NAME = dict(STATUSES)
ROLE_NAME = {"owner": "管理员", "staff": "运营"}

# 两类提交在后台长得一样，只是字段不同。字段：(列名, 显示名, 是否在列表里显示)
KINDS = {
    "needs": {
        "table": "needs", "title": "需求", "main": "what",
        "fields": [("what", "想做什么", True), ("stage", "环节", True), ("plat", "平台", True), ("contact", "联系方式", True)],
        "search": ("what", "plat", "contact", "note"),
    },
    "partners": {
        "table": "partner_applies", "title": "合作意向", "main": "name",
        "fields": [("name", "称呼", True), ("kind", "合作方式", True), ("company", "公司或店铺", True),
                   ("contact", "联系方式", True), ("detail", "说明", False)],
        "search": ("name", "company", "contact", "detail", "note"),
    },
}


class NeedLogin(Exception):
    pass


class Denied(Exception):
    def __init__(self, msg="没有权限"):
        self.msg = msg


def clean(v, limit):
    """去掉控制字符和首尾空白；超长返回 None。"""
    if not isinstance(v, str):
        return "" if v is None else None
    v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", v).strip()
    return v if len(v) <= limit else None


def local_time(iso):
    if not iso:
        return ""
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(TZ).strftime("%m-%d %H:%M")


def csv_cell(v):
    """表格软件会把 = + - @ 开头的格子当公式，前面垫一个单引号。"""
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def create_app(data_dir=None, site_dir=None, content_dir=None, root=None):
    """data_dir 放数据库；site_dir 是线上那份页面（发布时整体替换它）；content_dir 是内容文件（第一次启动从这里导入，
    发布后写回这里）；root 是项目根目录（里面有 build.py）。不传就看环境变量，再不行用项目里的默认位置。"""
    data = Path(data_dir or os.environ.get("ACCIO_DATA") or HERE.parent / "data")
    data.mkdir(parents=True, exist_ok=True)
    db_path = str(data / "accio.db")
    migrate(db_path)
    site = site_dir or os.environ.get("ACCIO_SITE")
    root = Path(root or os.environ.get("ACCIO_ROOT") or HERE.parent.parent)
    files = content_dir or os.environ.get("ACCIO_CONTENT_DIR") or (root / "content" if data_dir is None else None)
    cfg = SimpleNamespace(db_path=db_path, data=data, root=root, content_dir=Path(files) if files else None,
                          site=Path(site) if site else data / "site", preview=data / "preview")
    with open_db(db_path) as c:
        empty = not c.execute("SELECT 1 FROM docs LIMIT 1").fetchone()
    if empty and cfg.content_dir and (cfg.content_dir / "site.json").exists():
        content.import_files(db_path, cfg.content_dir)          # 第一次启动：把现有的内容文件收进库
    secure_cookie = os.environ.get("ACCIO_COOKIE_SECURE") == "1"
    trust_proxy = os.environ.get("ACCIO_TRUST_PROXY") == "1"

    app = FastAPI(title="Accio Work 案例库后端", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.db_path, app.state.cfg = db_path, cfg
    tpl = Jinja2Templates(directory=str(HERE / "templates"))
    tpl.env.filters["t"] = local_time
    tpl.env.globals.update(STATUSES=STATUSES, STATUS_NAME=STATUS_NAME, ROLE_NAME=ROLE_NAME, KINDS=KINDS,
                           MIN_PASSWORD=security.MIN_PASSWORD)
    submit_limit, login_limit, login_fail = security.Limiter(), security.Limiter(), security.Limiter()

    def db():
        return open_db(db_path)

    def ip(request):
        if trust_proxy and request.headers.get("x-real-ip"):
            return request.headers["x-real-ip"]
        return request.client.host if request.client else "?"

    def same_origin(request):
        """浏览器发的提交都带 Origin；带了就必须是本站。"""
        o = request.headers.get("origin")
        return not o or urlsplit(o).netloc == request.headers.get("host", "")

    def log(c, me, action, target="", detail=""):
        c.execute("INSERT INTO audit_log(at,admin_id,admin_name,action,target,detail) VALUES(?,?,?,?,?,?)",
                  (now(), me["id"] if me else None, (me["name"] or me["username"]) if me else "", action, target, detail))

    app.mount("/admin/static", StaticFiles(directory=str(HERE / "static")), name="admin-static")   # 要排在 /admin/{kind} 前面

    # ---------- 访客提交 ----------
    async def read_json(request):
        try:
            if int(request.headers.get("content-length") or 0) > MAX_BODY:
                return None
        except ValueError:
            return None
        raw = b""
        async for chunk in request.stream():
            raw += chunk
            if len(raw) > MAX_BODY:
                return None
        try:
            d = json.loads(raw or b"{}")
        except ValueError:
            return None
        return d if isinstance(d, dict) else None

    def fail(msg, code=400):
        return JSONResponse({"ok": False, "error": msg}, status_code=code)

    async def accept(request, build):
        """两个提交接口共用：查来源、读内容、挡机器人、限频率，再交给 build 校验并入库。"""
        if not same_origin(request):
            return fail("请在本站页面里提交", 403)
        d = await read_json(request)
        if d is None:
            return fail("内容太长或格式不对")
        if d.get("leave_blank"):                      # 页面上看不见的输入框，只有机器人会填
            return JSONResponse({"ok": True})
        row, err = build(d)
        if err:
            return fail(err)
        who = ip(request)
        if not submit_limit.allow("d:" + who, 30, 86400) or not submit_limit.allow("m:" + who, 5, 600):
            return fail("提交太频繁，过一会儿再试", 429)
        table, cols = row
        t = now()
        with db() as c:
            c.execute(f"INSERT INTO {table}({','.join(cols)},created_at,updated_at) VALUES({','.join('?' * (len(cols) + 2))})",
                      (*cols.values(), t, t))
        return JSONResponse({"ok": True})

    @app.post("/api/needs")
    async def post_need(request: Request):
        def build(d):
            what, plat, contact = clean(d.get("what"), 1000), clean(d.get("plat"), 60), clean(d.get("contact"), 120)
            stage = d.get("stage") if d.get("stage") in STAGE_NAMES else ""
            if what is None or plat is None or contact is None:
                return None, "有一项写得太长了"
            if len(what) < 5:
                return None, "请把想做的事写具体一点"
            if len(contact) < 3:
                return None, "请留一个联系方式"
            return ("needs", {"what": what, "stage": stage, "plat": plat, "contact": contact}), None
        return await accept(request, build)

    @app.post("/api/partners")
    async def post_partner(request: Request):
        def build(d):
            name, company = clean(d.get("name"), 40), clean(d.get("company"), 80)
            contact, detail = clean(d.get("contact"), 120), clean(d.get("detail"), 1000)
            if None in (name, company, contact, detail):
                return None, "有一项写得太长了"
            if d.get("kind") not in PARTNER_KINDS:
                return None, "请选一种合作方式"
            if not name:
                return None, "请写一下怎么称呼你"
            if len(contact) < 3:
                return None, "请留一个联系方式"
            return ("partner_applies", {"kind": d["kind"], "name": name, "company": company, "contact": contact, "detail": detail}), None
        return await accept(request, build)

    @app.get("/api/health")
    def health():
        with db() as c:
            c.execute("SELECT 1")
        return {"ok": True}

    # ---------- 登录 ----------
    def session(request):
        token = request.cookies.get(COOKIE)
        if not token:
            return None
        with db() as c:
            return c.execute(
                "SELECT a.*, s.csrf, s.token_hash FROM sessions s JOIN admins a ON a.id=s.admin_id "
                "WHERE s.token_hash=? AND s.expires_at>? AND a.active=1", (security.token_hash(token), now())).fetchone()

    def need_login(request, owner=False):
        me = session(request)
        if not me:
            raise NeedLogin()
        if owner and me["role"] != "owner":
            raise Denied("只有管理员能管账号")
        return me

    async def posted(request, me):
        """读后台表单，核对来源和防伪造令牌。"""
        form = await request.form()
        if not same_origin(request) or not hmac.compare_digest(str(form.get("csrf", "")), me["csrf"]):
            raise Denied("页面放太久了，请返回刷新后再试")
        return form

    def render(request, name, me=None, status_code=200, **ctx):
        new, pending = {}, 0
        if me:                                    # 顶栏上的“待处理”数字，和“发布”旁边还没发布的改动数
            with db() as c:
                new = {x: c.execute(f"SELECT COUNT(*) FROM {KINDS[x]['table']} WHERE status='new'").fetchone()[0] for x in KINDS}
                pending = c.execute("SELECT COUNT(*) FROM docs WHERE rev>?", (content.published_rev(c),)).fetchone()[0]
        return tpl.TemplateResponse(request, name, {"me": me, "new": new, "pending": pending, **ctx}, status_code=status_code)

    def go(url):
        return RedirectResponse(url, status_code=303)

    @app.exception_handler(NeedLogin)
    async def _need_login(request: Request, exc):
        nxt = request.url.path + ("?" + request.url.query if request.url.query else "")
        return go("/admin/login" + (f"?next={quote(nxt, safe='')}" if request.method == "GET" and nxt != "/admin/" else ""))

    @app.exception_handler(Denied)
    async def _denied(request: Request, exc):
        return render(request, "message.html", session(request), 403, title="做不了", text=exc.msg)

    @app.middleware("http")
    async def headers(request: Request, call_next):
        resp = await call_next(request)
        path = request.url.path
        if path.startswith(("/admin", "/api")):
            resp.headers["Cache-Control"] = "no-store"
            resp.headers["X-Robots-Tag"] = "noindex"
            resp.headers["X-Content-Type-Options"] = "nosniff"
            resp.headers["Referrer-Policy"] = "same-origin"
            if not path.startswith("/admin/preview/"):      # 预览的是前台页面，按前台的规矩来
                resp.headers["X-Frame-Options"] = "DENY"
                resp.headers["Content-Security-Policy"] = ("default-src 'self'; img-src 'self' https: data:; frame-ancestors 'none'; "
                                                           "form-action 'self'; base-uri 'none'")
        else:                                               # 前台页面：每次都问一下有没有变，发布完马上看到新的
            resp.headers.setdefault("Cache-Control", "no-cache")
        return resp

    def safe_next(v):
        return v if isinstance(v, str) and re.fullmatch(r"/admin/[\w\-./?=&%]*", v) and "//" not in v else "/admin/"

    @app.get("/admin/login")
    def login_page(request: Request, next: str = ""):
        if session(request):
            return go(safe_next(next))
        return render(request, "login.html", next=next)

    @app.post("/admin/login")
    async def login(request: Request):
        form = await request.form()
        username, pw, nxt = str(form.get("username", "")).strip(), str(form.get("password", "")), str(form.get("next", ""))

        def again(msg, code=400):
            return render(request, "login.html", status_code=code, next=nxt, error=msg, username=username)

        if not same_origin(request):
            return again("请从登录页提交", 403)
        key = username.lower()
        if not login_limit.allow(ip(request), 20, 600) or login_fail.count(key, 900) >= 5:
            return again("试的次数太多，15 分钟后再试", 429)
        with db() as c:
            a = c.execute("SELECT * FROM admins WHERE username=?", (username,)).fetchone()
        ok = security.check_password(pw, a["pw_hash"] if a else security.DUMMY)
        if not (a and ok and a["active"]):
            login_fail.add(key)
            return again("账号或密码不对")
        login_fail.clear(key)
        token, t = security.new_token(), datetime.now(timezone.utc)
        with db() as c:
            c.execute("DELETE FROM sessions WHERE expires_at<=?", (now(),))
            c.execute("INSERT INTO sessions VALUES(?,?,?,?,?)",
                      (security.token_hash(token), a["id"], security.new_token(), now(),
                       (t + timedelta(hours=SESSION_HOURS)).strftime("%Y-%m-%dT%H:%M:%SZ")))
            c.execute("UPDATE admins SET last_login=? WHERE id=?", (now(), a["id"]))
            log(c, a, "登录")
        resp = go(safe_next(nxt))
        resp.set_cookie(COOKIE, token, max_age=SESSION_HOURS * 3600, httponly=True, samesite="lax", secure=secure_cookie, path="/admin")
        return resp

    @app.post("/admin/logout")
    async def logout(request: Request):
        me = need_login(request)
        await posted(request, me)
        with db() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (me["token_hash"],))
        resp = go("/admin/login")
        resp.delete_cookie(COOKIE, path="/admin")
        return resp

    @app.get("/admin")
    @app.get("/admin/")
    def admin_home(request: Request):
        need_login(request)
        return go("/admin/needs")

    # ---------- 改自己的密码 ----------
    @app.get("/admin/password")
    def password_page(request: Request, ok: str = ""):
        return render(request, "password.html", need_login(request), ok=ok)

    @app.post("/admin/password")
    async def password_save(request: Request):
        me = need_login(request)
        form = await posted(request, me)
        old, new, again = (str(form.get(k, "")) for k in ("old", "new", "again"))
        err = ("现在的密码不对" if not security.check_password(old, me["pw_hash"]) else
               f"新密码至少 {security.MIN_PASSWORD} 位" if len(new) < security.MIN_PASSWORD else
               "两次输入的新密码不一样" if new != again else "")
        if err:
            return render(request, "password.html", me, 400, error=err)
        with db() as c:
            c.execute("UPDATE admins SET pw_hash=? WHERE id=?", (security.hash_password(new), me["id"]))
            c.execute("DELETE FROM sessions WHERE admin_id=? AND token_hash<>?", (me["id"], me["token_hash"]))
            log(c, me, "改了自己的密码")
        return go("/admin/password?ok=1")

    # ---------- 账号（只有管理员能进） ----------
    def accounts_view(request, me, status_code=200, **ctx):
        with db() as c:
            rows = c.execute("SELECT * FROM admins ORDER BY active DESC, id").fetchall()
        return render(request, "accounts.html", me, status_code, rows=rows, **ctx)

    @app.get("/admin/accounts")
    def accounts(request: Request, ok: str = ""):
        return accounts_view(request, need_login(request, owner=True), ok=ok)

    @app.post("/admin/accounts")
    async def account_add(request: Request):
        me = need_login(request, owner=True)
        form = await posted(request, me)
        username, name = str(form.get("username", "")).strip(), clean(str(form.get("name", "")), 40) or ""
        pw, role = str(form.get("password", "")), "owner" if form.get("role") == "owner" else "staff"
        err = ("账号用 3 到 32 位字母、数字或 . _ -" if not re.fullmatch(r"[A-Za-z0-9._-]{3,32}", username) else
               f"密码至少 {security.MIN_PASSWORD} 位" if len(pw) < security.MIN_PASSWORD else "")
        if not err:
            with db() as c:
                if c.execute("SELECT 1 FROM admins WHERE username=?", (username,)).fetchone():
                    err = "这个账号已经有了"
                else:
                    c.execute("INSERT INTO admins(username,name,pw_hash,role,created_at) VALUES(?,?,?,?,?)",
                              (username, name, security.hash_password(pw), role, now()))
                    log(c, me, "新建账号", f"admin:{username}", ROLE_NAME[role])
        if err:
            return accounts_view(request, me, 400, error=err, form={"username": username, "name": name, "role": role})
        return go("/admin/accounts?ok=1")

    @app.post("/admin/accounts/{aid:int}")
    async def account_change(request: Request, aid: int):
        me = need_login(request, owner=True)
        form = await posted(request, me)
        act = form.get("act")
        with db() as c:
            a = c.execute("SELECT * FROM admins WHERE id=?", (aid,)).fetchone()
            if not a:
                raise Denied("没有这个账号")
            if act == "toggle":
                if a["id"] == me["id"]:
                    raise Denied("不能停用自己")
                c.execute("UPDATE admins SET active=? WHERE id=?", (0 if a["active"] else 1, aid))
                c.execute("DELETE FROM sessions WHERE admin_id=?", (aid,))
                log(c, me, "停用账号" if a["active"] else "启用账号", f"admin:{a['username']}")
            elif act == "password":
                pw = str(form.get("password", ""))
                if len(pw) < security.MIN_PASSWORD:
                    raise Denied(f"密码至少 {security.MIN_PASSWORD} 位")
                c.execute("UPDATE admins SET pw_hash=? WHERE id=?", (security.hash_password(pw), aid))
                c.execute("DELETE FROM sessions WHERE admin_id=? AND token_hash<>?", (aid, me["token_hash"]))
                log(c, me, "重设密码", f"admin:{a['username']}")
        return go("/admin/accounts?ok=1")

    # ---------- 内容和发布（要排在 /admin/{kind} 前面） ----------
    content_admin.register(app, SimpleNamespace(cfg=cfg, db=db, need_login=need_login, posted=posted, render=render, go=go,
                                                 log=log, Denied=Denied))

    # ---------- 需求、合作意向 ----------
    def kind_of(kind):
        if kind not in KINDS:
            raise Denied("没有这个页面")
        return KINDS[kind]

    def where(k, status, q):
        conds, args = [], []
        if status in STATUS_NAME:
            conds.append("status=?")
            args.append(status)
        q = (q or "").strip()[:60]
        if q:
            like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            conds.append("(" + " OR ".join(f"{col} LIKE ? ESCAPE '\\'" for col in k["search"]) + ")")
            args += [like] * len(k["search"])
        return (" WHERE " + " AND ".join(conds) if conds else ""), args, q

    @app.get("/admin/{kind}")
    def items(request: Request, kind: str, status: str = "new", q: str = "", page: int = 1):
        me, k = need_login(request), kind_of(kind)
        sql, args, q = where(k, status, q)
        page = max(1, page)
        with db() as c:
            counts = dict(c.execute(f"SELECT status, COUNT(*) FROM {k['table']} GROUP BY status").fetchall())
            total = c.execute(f"SELECT COUNT(*) FROM {k['table']}{sql}", args).fetchone()[0]
            rows = c.execute(f"SELECT * FROM {k['table']}{sql} ORDER BY id DESC LIMIT ? OFFSET ?",
                             (*args, PER_PAGE, (page - 1) * PER_PAGE)).fetchall()
        return render(request, "items.html", me, kind=kind, k=k, rows=rows, counts=counts, all_count=sum(counts.values()),
                      total=total, status=status if status in STATUS_NAME else "", q=q, page=page,
                      pages=max(1, -(-total // PER_PAGE)))

    @app.get("/admin/{kind}/export.csv")
    def export(request: Request, kind: str, status: str = "", q: str = ""):
        me, k = need_login(request), kind_of(kind)
        sql, args, q = where(k, status, q)
        cols = [f[0] for f in k["fields"]]
        with db() as c:
            rows = c.execute(f"SELECT * FROM {k['table']}{sql} ORDER BY id DESC", args).fetchall()
            log(c, me, "导出" + k["title"], kind, f"{len(rows)} 条")
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow(["编号", "提交时间"] + [f[1] for f in k["fields"]] + ["状态", "备注"])
        for r in rows:
            w.writerow([r["id"], local_time(r["created_at"])] + [csv_cell(r[x]) for x in cols] + [STATUS_NAME[r["status"]], csv_cell(r["note"])])
        name = quote(f"{k['title']}-{datetime.now(TZ):%Y%m%d}.csv")
        return Response("﻿" + out.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{name}"})

    def one(c, k, item_id):
        r = c.execute(f"SELECT t.*, a.name AS by_name, a.username AS by_user FROM {k['table']} t "
                      "LEFT JOIN admins a ON a.id=t.updated_by WHERE t.id=?", (item_id,)).fetchone()
        if not r:
            raise Denied("没有这一条")
        return r

    @app.get("/admin/{kind}/{item_id:int}")
    def item(request: Request, kind: str, item_id: int, ok: str = ""):
        me, k = need_login(request), kind_of(kind)
        with db() as c:
            r = one(c, k, item_id)
            logs = c.execute("SELECT * FROM audit_log WHERE target=? ORDER BY id DESC LIMIT 20", (f"{kind}:{item_id}",)).fetchall()
        return render(request, "item.html", me, kind=kind, k=k, r=r, logs=logs, ok=ok)

    @app.post("/admin/{kind}/{item_id:int}")
    async def item_save(request: Request, kind: str, item_id: int):
        me, k = need_login(request), kind_of(kind)
        form = await posted(request, me)
        status, note = str(form.get("status", "")), clean(str(form.get("note", "")), 2000)
        if status not in STATUS_NAME or note is None:
            raise Denied("状态不对，或备注超过 2000 字")
        with db() as c:
            r = one(c, k, item_id)
            changed = [f"{STATUS_NAME[r['status']]} → {STATUS_NAME[status]}"] if status != r["status"] else []
            if note != r["note"]:
                changed.append("改了备注")
            if changed:
                c.execute(f"UPDATE {k['table']} SET status=?, note=?, updated_at=?, updated_by=? WHERE id=?",
                          (status, note, now(), me["id"], item_id))
                log(c, me, "处理" + k["title"], f"{kind}:{item_id}", "，".join(changed))
        return go(f"/admin/{kind}/{item_id}?ok=1")

    if site:
        app.mount("/", StaticFiles(directory=site, html=True, check_dir=False), name="site")   # 目录可能第一次发布后才有
    return app


app = create_app()
