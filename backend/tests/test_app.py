"""后端第一步的测试：提交、登录、后台处理、权限。跑法：.venv/bin/python -m pytest -q"""
import re

import pytest
from fastapi.testclient import TestClient

from app import security
from app.db import now, open_db
from app.main import create_app

PW = "test-password-123"
NEED = {"what": "想把上个月的询盘按国家分好类", "stage": "询盘客户", "plat": "阿里国际站", "contact": "dingding: abc"}
APPLY = {"kind": "服务商入驻", "name": "王先生", "company": "某代运营", "contact": "a@example.com", "detail": "想接需求"}


@pytest.fixture
def app(tmp_path):
    a = create_app(str(tmp_path))
    with open_db(a.state.db_path) as c:
        for u, role in (("boss", "owner"), ("staff1", "staff")):
            c.execute("INSERT INTO admins(username,name,pw_hash,role,created_at) VALUES(?,?,?,?,?)",
                      (u, u, security.hash_password(PW), role, now()))
    return a


@pytest.fixture
def web(app):
    return TestClient(app, follow_redirects=False)


def rows(app, table):
    with open_db(app.state.db_path) as c:
        return [dict(r) for r in c.execute(f"SELECT * FROM {table} ORDER BY id")]


def login(web, user="boss", pw=PW):
    return web.post("/admin/login", data={"username": user, "password": pw})


def csrf(web, url="/admin/password"):
    return re.search(r'name="csrf" value="([^"]+)"', web.get(url).text).group(1)


# ---------- 访客提交 ----------
def test_need_is_saved(app, web):
    r = web.post("/api/needs", json=NEED)
    assert r.json() == {"ok": True}
    (n,) = rows(app, "needs")
    assert (n["what"], n["stage"], n["plat"], n["contact"], n["status"], n["public"]) == (NEED["what"], "询盘客户", "阿里国际站", "dingding: abc", "new", 0)


def test_partner_is_saved(app, web):
    assert web.post("/api/partners", json=APPLY).json() == {"ok": True}
    (p,) = rows(app, "partner_applies")
    assert p["kind"] == "服务商入驻" and p["name"] == "王先生" and p["status"] == "new"


@pytest.mark.parametrize("change,msg", [
    ({"what": "短"}, "具体"), ({"contact": ""}, "联系方式"), ({"what": "长" * 1001}, "太长"), ({"plat": "x" * 61}, "太长"), ({"what": 5}, "太长"),
])
def test_need_rejects_bad_input(app, web, change, msg):
    r = web.post("/api/needs", json={**NEED, **change})
    assert r.status_code == 400 and msg in r.json()["error"] and not rows(app, "needs")


@pytest.mark.parametrize("change,msg", [({"kind": "别的"}, "合作方式"), ({"name": " "}, "称呼"), ({"contact": "a"}, "联系方式")])
def test_partner_rejects_bad_input(app, web, change, msg):
    r = web.post("/api/partners", json={**APPLY, **change})
    assert r.status_code == 400 and msg in r.json()["error"] and not rows(app, "partner_applies")


def test_unknown_stage_is_blanked_and_text_is_cleaned(app, web):
    web.post("/api/needs", json={**NEED, "stage": "<b>", "what": "  帮我做一份\x00店铺日报  "})
    (n,) = rows(app, "needs")
    assert n["stage"] == "" and n["what"] == "帮我做一份店铺日报"


def test_robot_trap_is_dropped_quietly(app, web):
    assert web.post("/api/needs", json={**NEED, "leave_blank": "http://spam"}).json() == {"ok": True}
    assert not rows(app, "needs")


def test_other_site_cannot_submit(app, web):
    r = web.post("/api/needs", json=NEED, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403 and not rows(app, "needs")
    assert web.post("/api/needs", json=NEED, headers={"Origin": "http://testserver"}).json() == {"ok": True}


def test_too_big_or_not_json(app, web):
    assert web.post("/api/needs", content=b"x" * 9000).status_code == 400
    assert web.post("/api/needs", content=b"[1]").status_code == 400
    assert not rows(app, "needs")


def test_submit_is_rate_limited(app, web):
    codes = [web.post("/api/needs", json=NEED).status_code for _ in range(7)]
    assert codes == [200] * 5 + [429] * 2 and len(rows(app, "needs")) == 5


# ---------- 登录 ----------
def test_admin_needs_login(web):
    for url in ("/admin/", "/admin/needs", "/admin/partners", "/admin/needs/1", "/admin/accounts", "/admin/needs/export.csv", "/admin/password"):
        r = web.get(url)
        assert r.status_code == 303 and r.headers["location"].startswith("/admin/login"), url
    assert web.post("/admin/needs/1", data={"status": "done"}).status_code == 303


def test_login_and_logout(web):
    assert "账号或密码不对" in login(web, pw="wrong-password").text
    assert "账号或密码不对" in login(web, user="nobody").text
    r = login(web)
    assert r.status_code == 303 and r.headers["location"] == "/admin/"
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie and "path=/admin" in cookie
    assert web.get("/admin/needs").status_code == 200
    assert web.post("/admin/logout", data={"csrf": "wrong"}).status_code == 403
    assert web.post("/admin/logout", data={"csrf": csrf(web)}).status_code == 303
    assert web.get("/admin/needs").status_code == 303


def test_login_locks_after_five_failures(web):
    for _ in range(5):
        assert login(web, pw="wrong-password").status_code == 400
    r = login(web)                       # 这回密码是对的，也得等
    assert r.status_code == 429 and "15 分钟" in r.text


def test_login_next_stays_inside_admin(web):
    r = web.post("/admin/login", data={"username": "boss", "password": PW, "next": "https://evil.example/"})
    assert r.headers["location"] == "/admin/"
    web.cookies.clear()
    r = web.post("/admin/login", data={"username": "boss", "password": PW, "next": "/admin/partners?status=all"})
    assert r.headers["location"] == "/admin/partners?status=all"


def test_disabled_account_cannot_login(app, web):
    with open_db(app.state.db_path) as c:
        c.execute("UPDATE admins SET active=0 WHERE username='staff1'")
    assert login(web, user="staff1").status_code == 400


# ---------- 后台处理 ----------
def test_list_filter_search_and_detail(app, web):
    web.post("/api/needs", json=NEED)
    web.post("/api/needs", json={**NEED, "what": "<script>alert(1)</script> 想做独立站"})
    login(web)
    page = web.get("/admin/needs").text
    assert "想把上个月的询盘" in page and "&lt;script&gt;" in page and "<script>alert" not in page
    assert "想做独立站" not in web.get("/admin/needs?status=all&q=询盘").text
    assert "这里还没有" in web.get("/admin/needs?status=done").text
    assert "没搜到" in web.get("/admin/needs?status=all&q=100%25").text
    assert "dingding: abc" in web.get("/admin/needs/1").text
    assert web.get("/admin/needs/99").status_code == 403
    assert web.get("/admin/nothing").status_code == 403


def test_change_status_and_note(app, web):
    web.post("/api/needs", json=NEED)
    login(web)
    token = csrf(web, "/admin/needs/1")
    assert web.post("/admin/needs/1", data={"status": "doing", "note": "已加钉钉"}).status_code == 403      # 没带令牌
    assert rows(app, "needs")[0]["status"] == "new"
    assert web.post("/admin/needs/1", data={"csrf": token, "status": "nope", "note": ""}).status_code == 403
    r = web.post("/admin/needs/1", data={"csrf": token, "status": "doing", "note": "已加钉钉"})
    assert r.status_code == 303
    n = rows(app, "needs")[0]
    assert (n["status"], n["note"]) == ("doing", "已加钉钉") and n["updated_by"] == 1
    page = web.get("/admin/needs/1?ok=1").text
    assert "已保存" in page and "待处理 → 跟进中，改了备注" in page
    assert "跟进中" in web.get("/admin/needs?status=doing").text


def test_forged_post_from_other_site_is_refused(app, web):
    web.post("/api/needs", json=NEED)
    login(web)
    token = csrf(web, "/admin/needs/1")
    r = web.post("/admin/needs/1", data={"csrf": token, "status": "spam", "note": ""}, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403 and rows(app, "needs")[0]["status"] == "new"


def test_export_csv(app, web):
    web.post("/api/needs", json={**NEED, "contact": "=cmd|' /C calc'!A0"})
    web.post("/api/partners", json=APPLY)
    login(web)
    r = web.get("/admin/needs/export.csv?status=all")
    text = r.content.decode("utf-8-sig")
    assert r.headers["content-type"].startswith("text/csv") and "attachment" in r.headers["content-disposition"]
    assert text.splitlines()[0] == "编号,提交时间,想做什么,环节,平台,联系方式,状态,备注"
    assert "'=cmd|" in text and "待处理" in text
    assert "王先生" in web.get("/admin/partners/export.csv").content.decode("utf-8-sig")


# ---------- 账号 ----------
def test_staff_cannot_manage_accounts(web):
    login(web, user="staff1")
    assert web.get("/admin/accounts").status_code == 403
    assert web.post("/admin/accounts", data={"csrf": csrf(web), "username": "hacker", "password": PW}).status_code == 403
    assert "账号</a>" not in web.get("/admin/needs").text


def test_owner_adds_disables_and_resets(app, web):
    login(web)
    token = csrf(web)
    assert web.post("/admin/accounts", data={"csrf": token, "username": "xiaoli", "name": "小李", "password": "short"}).status_code == 400
    assert web.post("/admin/accounts", data={"csrf": token, "username": "boss", "password": PW}).status_code == 400
    assert web.post("/admin/accounts", data={"csrf": token, "username": "xiaoli", "name": "小李", "password": PW}).status_code == 303
    new = TestClient(app, follow_redirects=False)
    assert login(new, user="xiaoli").status_code == 303
    assert web.post("/admin/accounts/3", data={"csrf": token, "act": "password", "password": "another-password-9"}).status_code == 303
    assert new.get("/admin/needs").status_code == 303                       # 被重设密码后，原来的登录失效
    assert login(new, user="xiaoli", pw="another-password-9").status_code == 303
    assert web.post("/admin/accounts/1", data={"csrf": token, "act": "toggle"}).status_code == 403     # 不能停用自己
    assert web.post("/admin/accounts/3", data={"csrf": token, "act": "toggle"}).status_code == 303
    assert new.get("/admin/needs").status_code == 303


def test_change_own_password(web):
    login(web)
    token = csrf(web)
    bad = web.post("/admin/password", data={"csrf": token, "old": "wrong-password", "new": "brand-new-pass-1", "again": "brand-new-pass-1"})
    assert bad.status_code == 400 and "现在的密码不对" in bad.text
    assert web.post("/admin/password", data={"csrf": token, "old": PW, "new": "brand-new-pass-1", "again": "different-pass-1"}).status_code == 400
    assert web.post("/admin/password", data={"csrf": token, "old": PW, "new": "brand-new-pass-1", "again": "brand-new-pass-1"}).status_code == 303
    web.cookies.clear()
    assert login(web).status_code == 400
    assert login(web, pw="brand-new-pass-1").status_code == 303


def test_admin_pages_are_not_cached_or_framed(web):
    h = web.get("/admin/login").headers
    assert h["cache-control"] == "no-store" and h["x-frame-options"] == "DENY" and "frame-ancestors 'none'" in h["content-security-policy"]


def test_password_hash():
    h = security.hash_password("correct horse battery")
    assert h.startswith("scrypt$") and "correct" not in h
    assert security.check_password("correct horse battery", h) and not security.check_password("wrong", h) and not security.check_password("x", "garbage")
