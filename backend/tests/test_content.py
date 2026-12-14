"""第二步的测试：内容进库、后台增改、预览、发布。用的是项目里真实的内容（复制到临时目录，不动原件）。"""
import json
import re
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import content, security
from app.db import now, open_db
from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent.parent
PW = "test-password-123"


@pytest.fixture
def app(tmp_path):
    files = tmp_path / "content"
    files.mkdir()
    for name in ("site.json", "hub.json"):
        shutil.copy(ROOT / "content" / name, files / name)
    for name in ("cases", "guides"):
        shutil.copytree(ROOT / "content" / name, files / name)
    a = create_app(str(tmp_path / "data"), str(tmp_path / "site"), str(files), str(ROOT))
    with open_db(a.state.db_path) as c:
        for u, role in (("boss", "owner"), ("staff1", "staff")):
            c.execute("INSERT INTO admins(username,name,pw_hash,role,created_at) VALUES(?,?,?,?,?)",
                      (u, u, security.hash_password(PW), role, now()))
    return a


@pytest.fixture
def web(app):
    w = TestClient(app, follow_redirects=False)
    assert w.post("/admin/login", data={"username": "boss", "password": PW}).status_code == 303
    w.csrf = re.search(r'name="csrf" value="([^"]+)"', w.get("/admin/password").text).group(1)
    return w


def q(app, sql, *args):
    with open_db(app.state.db_path) as c:
        return [dict(r) for r in c.execute(sql, args)]


def doc(app, kind, slug=None):
    rows = q(app, "SELECT * FROM docs WHERE type=? AND slug=?", kind, slug) if slug else q(app, "SELECT * FROM docs WHERE type=? ORDER BY id", kind)
    d = rows[0]
    d["json"] = json.loads(d["data"])
    return d


def free_case(app):
    """没被首页、需求示例引用的案例，随便改、随便下线。"""
    site, market = doc(app, "site", "site")["json"], doc(app, "hub", "market")["json"]
    used = set(site["featured"]) | {d["slug"] for d in site["demo"].values()} | {n["case"] for n in market["needs"]}
    return next(d for d in (doc(app, "case", r["slug"]) for r in q(app, "SELECT slug FROM docs WHERE type='case' ORDER BY slug LIMIT 40")) if d["slug"] not in used)


def save(web, d, data, **more):
    return web.post(f"/admin/content/{d['type']}/{d['id']}", data={"csrf": web.csrf, "data": json.dumps(data, ensure_ascii=False), **more})


def publish(web, act="publish"):
    return web.post("/admin/publish", data={"csrf": web.csrf, "act": act})


def pending(app):
    with open_db(app.state.db_path) as c:
        return c.execute("SELECT COUNT(*) FROM docs WHERE rev>?", (content.published_rev(c),)).fetchone()[0]


def test_first_start_imports_everything(app):
    n = dict((r["type"], r["n"]) for r in q(app, "SELECT type, COUNT(*) n FROM docs GROUP BY type"))
    assert n["case"] == len(list((ROOT / "content/cases").glob("*.json"))) and n["guide"] == 7 and n["hub"] == 5 and n["site"] == 1
    assert pending(app) == 0
    with open_db(app.state.db_path) as c:
        assert content.cross_problems(c) == []
        files, _, off = content.snapshot(c)
    assert not off and files["site.json"] == json.loads((ROOT / "content/site.json").read_text(encoding="utf-8"))
    assert files["hub.json"] == json.loads((ROOT / "content/hub.json").read_text(encoding="utf-8"))


def test_every_existing_doc_passes_validation(app):
    site = doc(app, "site", "site")["json"]
    bad = [(r["slug"], e) for r in q(app, "SELECT type, slug, data FROM docs") if (e := content.validate(r["type"], r["slug"], json.loads(r["data"]), site))]
    assert not bad, bad[:3]


def test_content_pages_need_login(app):
    w = TestClient(app, follow_redirects=False)
    for url in ("/admin/content/case", "/admin/content/case/1", "/admin/content/case/new", "/admin/publish", "/admin/preview/index.html"):
        assert w.get(url).headers.get("location", "").startswith("/admin/login"), url
    assert w.post("/admin/publish", data={"act": "publish"}).status_code == 303 and not (app.state.cfg.site / "index.html").exists()


def test_list_search_and_filters(app, web):
    d = free_case(app)
    page = web.get("/admin/content/case").text
    assert "新建案例" in page and "下一页" in page
    assert d["title"] in web.get("/admin/content/case", params={"q": d["slug"]}).text
    assert "没有符合的内容" in web.get("/admin/content/case?status=off").text
    assert "没有符合的内容" in web.get("/admin/content/case?changed=1").text
    assert web.get("/admin/content/guide").text.count("/admin/content/guide/") == 7
    hub = web.get("/admin/content/hub").text
    assert "课程中心" in hub and "需求示例" in hub and "网站设置" in hub
    assert web.get("/admin/content/nothing").status_code == 403


def test_edit_then_publish(app, web):
    d, cfg = free_case(app), app.state.cfg
    assert publish(web).status_code == 303                       # 先发布一次，线上有了原来的样子
    live = cfg.site / "cases" / f"{d['slug']}.html"
    assert d["title"] in live.read_text(encoding="utf-8")
    page = web.get(f"/admin/content/case/{d['id']}").text
    assert 'id="editor"' in page and d["title"] in page and "editor.js" in page

    new = {**d["json"], "title": "改过的标题：测试用"}
    assert save(web, d, new).headers["location"] == f"/admin/content/case/{d['id']}?ok=1"
    after = doc(app, "case", d["slug"])
    assert after["title"] == "改过的标题：测试用" and after["rev"] > d["rev"] and after["updated_by"] == 1
    assert pending(app) == 1 and "待发布" in web.get("/admin/content/case?changed=1").text
    assert "改动还没发布" in web.get(f"/admin/content/case/{d['id']}").text
    assert "改过的标题" not in live.read_text(encoding="utf-8")       # 只是保存，线上不变
    (v,) = q(app, "SELECT * FROM doc_versions WHERE doc_id=?", d["id"])
    assert json.loads(v["data"])["title"] == d["title"]

    assert save(web, d, new).status_code == 303 and len(q(app, "SELECT 1 FROM doc_versions")) == 1     # 没变化不多存一版
    assert publish(web).headers["location"] == "/admin/publish?ok=1"
    assert "改过的标题：测试用" in live.read_text(encoding="utf-8")
    page = web.get("/admin/publish").text
    assert pending(app) == 0 and "没有待发布的改动" in page and str(cfg.site) not in page       # 记录里不带本机路径
    assert web.get(f"/cases/{d['slug']}.html").headers["cache-control"] == "no-cache"          # 发布完访客马上看到新的
    mirrored = json.loads((cfg.content_dir / "cases" / f"{d['slug']}.json").read_text(encoding="utf-8"))
    assert mirrored["title"] == "改过的标题：测试用"                 # 发布后内容文件也跟着变
    assert not Path(str(cfg.site) + ".new").exists() and not Path(str(cfg.site) + ".old").exists() and not (cfg.data / "build").exists()


@pytest.mark.parametrize("change,msg", [
    ({"title": ""}, "「标题」不能空"), ({"stage": "nope"}, "环节不在名单里"), ({"role": "路人"}, "身份不在名单里"),
    ({"slug": "another-slug"}, "网址名不能改"), ({"steps": "x"}, "步骤 应该是一组内容"), ({"platforms": [1]}, "平台 第 1 条 应该是文字"),
    ({"images": [{"src": "http://x/a.png", "alt": ""}]}, "https://"),
    ({"steps": [{"prompt": "a", "result": "b", "table": {"head": ["a", "b"], "rows": [["1"]]}}]}, "列数不一样"),
])
def test_bad_case_is_refused(app, web, change, msg):
    d = free_case(app)
    r = save(web, d, {**d["json"], **change})
    assert r.status_code == 400 and msg in r.text
    assert doc(app, "case", d["slug"])["data"] == d["data"] and pending(app) == 0


def test_broken_json_is_refused_and_kept_on_screen(app, web):
    d = free_case(app)
    r = web.post(f"/admin/content/case/{d['id']}", data={"csrf": web.csrf, "data": '{"title": "半截'})
    assert r.status_code == 400 and "格式不对" in r.text and "半截" in r.text and pending(app) == 0
    assert web.post(f"/admin/content/case/{d['id']}", data={"data": d["data"]}).status_code == 403      # 没带令牌


def test_offline_and_back(app, web):
    d, cfg = free_case(app), app.state.cfg
    publish(web)
    live, f = cfg.site / "cases" / f"{d['slug']}.html", cfg.content_dir / "cases" / f"{d['slug']}.json"
    assert live.exists() and f.exists()
    assert save(web, d, d["json"], status="off").status_code == 303
    assert "已下线" in web.get("/admin/content/case?status=off").text and live.exists()
    publish(web)
    assert not live.exists() and not f.exists()
    assert d["slug"] not in (cfg.site / "assets/all-cases.js").read_text(encoding="utf-8")
    assert save(web, d, d["json"], status="on").status_code == 303
    publish(web)
    assert live.exists() and json.loads(f.read_text(encoding="utf-8")) == d["json"]


def test_cannot_take_down_a_case_the_home_page_uses(app, web):
    slug = doc(app, "site", "site")["json"]["featured"][0]
    d = doc(app, "case", slug)
    r = save(web, d, d["json"], status="off")
    assert r.status_code == 400 and "首页精选用到的案例" in r.text and "已下线" in r.text
    assert doc(app, "case", slug)["status"] == "on" and pending(app) == 0


def test_hub_edit_shows_up_after_publish(app, web):
    news = doc(app, "hub", "news")
    data = json.loads(news["data"])
    data["updates"].insert(0, {"version": "9.9.9", "date": "2026-12-13", "summary": "测试用的一条更新", "tags": ["测试"], "url": "https://example.com/x"})
    assert save(web, news, data).status_code == 303
    assert publish(web).status_code == 303
    assert "测试用的一条更新" in (app.state.cfg.site / "news.html").read_text(encoding="utf-8")
    assert json.loads((app.state.cfg.content_dir / "hub.json").read_text(encoding="utf-8"))["news"]["updates"][0]["version"] == "9.9.9"
    market = doc(app, "hub", "market")
    bad = json.loads(market["data"])
    bad["needs"][0]["case"] = "no-such-case"
    r = save(web, market, bad)
    assert r.status_code == 400 and "对应的案例「no-such-case」不存在" in r.text
    assert save(web, market, {"oops": 1}).status_code == 400


def test_failed_build_leaves_the_site_alone(app, web, monkeypatch):
    d, cfg = free_case(app), app.state.cfg
    publish(web)
    before = (cfg.site / "index.html").read_text(encoding="utf-8")
    save(web, d, {**d["json"], "title": "生成会失败的那次"})
    monkeypatch.setattr(content, "run_build", lambda *a, **k: (False, "Traceback: 模拟生成出错"))
    r = publish(web)
    assert r.status_code == 400 and "没发布成" in r.text and "模拟生成出错" in r.text
    assert (cfg.site / "index.html").read_text(encoding="utf-8") == before
    assert "生成会失败" not in (cfg.site / "cases" / f"{d['slug']}.html").read_text(encoding="utf-8")
    assert pending(app) == 1 and not Path(str(cfg.site) + ".new").exists()
    assert json.loads((cfg.content_dir / "cases" / f"{d['slug']}.json").read_text(encoding="utf-8"))["title"] == d["title"]
    assert q(app, "SELECT ok FROM publishes ORDER BY id DESC LIMIT 1")[0]["ok"] == 0
    monkeypatch.undo()
    assert publish(web).status_code == 303 and pending(app) == 0


def test_real_build_error_is_caught(app, web):
    """真的让 build.py 出错：演示区指到一个不存在的步骤。"""
    cfg, site = app.state.cfg, doc(app, "site", "site")
    publish(web)
    before = (cfg.site / "index.html").read_text(encoding="utf-8")
    data = json.loads(site["data"])
    data["demo"][next(iter(data["demo"]))]["step"] = 99
    assert save(web, site, data).status_code == 303
    r = publish(web)
    assert r.status_code == 400 and "没发布成" in r.text
    assert (cfg.site / "index.html").read_text(encoding="utf-8") == before and (cfg.site / "cases").is_dir()


def test_preview_is_separate_and_private(app, web):
    d, cfg = free_case(app), app.state.cfg
    r = save(web, d, {**d["json"], "title": "只在预览里的标题"}, act="preview")
    assert r.headers["location"] == f"/admin/preview/cases/{d['slug']}.html"
    page = web.get(r.headers["location"])
    assert page.status_code == 200 and "只在预览里的标题" in page.text and "content-security-policy" not in page.headers
    assert web.get("/admin/preview/assets/style.css").status_code == 200
    assert not cfg.site.exists() and pending(app) == 1               # 预览不算发布
    assert web.get("/admin/preview/%2e%2e/accio.db").status_code in (403, 404)
    assert web.get("/admin/preview/nothing.html").status_code == 403
    assert publish(web, "preview").headers["location"] == "/admin/preview/index.html"
    assert TestClient(app, follow_redirects=False).get("/admin/preview/index.html").status_code == 303


def test_restore_old_version(app, web):
    d = free_case(app)
    save(web, d, {**d["json"], "title": "第二版"})
    save(web, d, {**d["json"], "title": "第三版"})
    v = q(app, "SELECT * FROM doc_versions WHERE doc_id=? ORDER BY id", d["id"])
    assert [json.loads(x["data"])["title"] for x in v] == [d["title"], "第二版"]
    page = web.get(f"/admin/content/case/{d['id']}").text
    assert "以前的版本" in page and page.count("/restore") == 2
    r = web.post(f"/admin/content/case/{d['id']}/restore", data={"csrf": web.csrf, "version": v[0]["id"]})
    assert r.status_code == 303 and doc(app, "case", d["slug"])["title"] == d["title"]
    assert len(q(app, "SELECT 1 FROM doc_versions WHERE doc_id=?", d["id"])) == 3
    assert web.post(f"/admin/content/case/{d['id']}/restore", data={"csrf": web.csrf, "version": "999"}).status_code == 403


def test_new_case(app, web):
    d = free_case(app)
    assert 'id="editor"' in web.get("/admin/content/case/new").text
    new = {**d["json"], "slug": "a-brand-new-case", "title": "新建的案例"}
    r = web.post("/admin/content/case/new", data={"csrf": web.csrf, "data": json.dumps(new, ensure_ascii=False)})
    assert r.status_code == 303 and doc(app, "case", "a-brand-new-case")["title"] == "新建的案例" and pending(app) == 1
    again = web.post("/admin/content/case/new", data={"csrf": web.csrf, "data": json.dumps(new, ensure_ascii=False)})
    assert again.status_code == 400 and "已经有案例在用" in again.text
    bad = web.post("/admin/content/case/new", data={"csrf": web.csrf, "data": json.dumps({**new, "slug": "Bad Slug!"})})
    assert bad.status_code == 400 and "网址名只能用" in bad.text
    publish(web)
    assert "新建的案例" in (app.state.cfg.site / "cases/a-brand-new-case.html").read_text(encoding="utf-8")


def test_only_owner_edits_site_settings(app, web):
    site = doc(app, "site", "site")
    assert web.get(f"/admin/content/site/{site['id']}").status_code == 200
    staff = TestClient(app, follow_redirects=False)
    staff.post("/admin/login", data={"username": "staff1", "password": PW})
    assert staff.get(f"/admin/content/site/{site['id']}").status_code == 403
    assert "网站设置" not in staff.get("/admin/content/hub").text
    assert staff.get("/admin/content/case").status_code == 200       # 普通运营能改内容


def test_import_again_takes_file_changes(app):
    cfg = app.state.cfg
    d = free_case(app)
    f = cfg.content_dir / "cases" / f"{d['slug']}.json"
    f.write_text(json.dumps({**d["json"], "title": "在文件里改的"}, ensure_ascii=False), encoding="utf-8")
    assert content.import_files(app.state.db_path, cfg.content_dir)[:2] == (0, 1)
    assert doc(app, "case", d["slug"])["title"] == "在文件里改的" and pending(app) == 0
    assert content.import_files(app.state.db_path, cfg.content_dir)[:2] == (0, 0)
