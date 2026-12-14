"""数据库：一个 SQLite 文件。改表结构就在 MIGRATIONS 末尾加一段，启动时自动补上。"""
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone

MIGRATIONS = ["""
CREATE TABLE admins(
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  name TEXT NOT NULL DEFAULT '',
  pw_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'staff',          -- owner 能管账号，staff 不能
  active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL,
  last_login TEXT
);
CREATE TABLE sessions(
  token_hash TEXT PRIMARY KEY,
  admin_id INTEGER NOT NULL REFERENCES admins(id) ON DELETE CASCADE,
  csrf TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL
);
CREATE TABLE needs(
  id INTEGER PRIMARY KEY,
  what TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT '',
  plat TEXT NOT NULL DEFAULT '',
  contact TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'new',
  public INTEGER NOT NULL DEFAULT 0,           -- 是否显示在需求市场，第三步才用
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  updated_by INTEGER REFERENCES admins(id)
);
CREATE INDEX needs_status ON needs(status, id);
CREATE TABLE partner_applies(
  id INTEGER PRIMARY KEY,
  kind TEXT NOT NULL,
  name TEXT NOT NULL,
  company TEXT NOT NULL DEFAULT '',
  contact TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'new',
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  updated_by INTEGER REFERENCES admins(id)
);
CREATE INDEX partner_status ON partner_applies(status, id);
CREATE TABLE audit_log(
  id INTEGER PRIMARY KEY,
  at TEXT NOT NULL,
  admin_id INTEGER,
  admin_name TEXT NOT NULL DEFAULT '',
  action TEXT NOT NULL,
  target TEXT NOT NULL DEFAULT '',
  detail TEXT NOT NULL DEFAULT ''
);
CREATE INDEX audit_target ON audit_log(target, id);
""", """
-- 第二步：内容进库。一条 docs 就是一个案例、一篇指南、一个栏目或网站设置，正文是 JSON。
CREATE TABLE docs(
  id INTEGER PRIMARY KEY,
  type TEXT NOT NULL,                          -- case / guide / hub / site
  slug TEXT NOT NULL,                          -- 案例的网址名；指南的环节；栏目的名字；site
  title TEXT NOT NULL DEFAULT '',
  stage TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'on',           -- on 已发布，off 下线
  data TEXT NOT NULL,
  rev INTEGER NOT NULL DEFAULT 0,              -- 每次保存加一；比上次发布时大的就是“还没发布的改动”
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  updated_by INTEGER REFERENCES admins(id),
  UNIQUE(type, slug)
);
CREATE INDEX docs_list ON docs(type, status, stage);
CREATE TABLE doc_versions(
  id INTEGER PRIMARY KEY,
  doc_id INTEGER NOT NULL REFERENCES docs(id) ON DELETE CASCADE,
  at TEXT NOT NULL,
  admin_name TEXT NOT NULL DEFAULT '',
  note TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL,
  data TEXT NOT NULL
);
CREATE INDEX doc_versions_doc ON doc_versions(doc_id, id);
CREATE TABLE publishes(
  id INTEGER PRIMARY KEY,
  at TEXT NOT NULL,
  admin_name TEXT NOT NULL DEFAULT '',
  kind TEXT NOT NULL,                          -- publish 发布，preview 预览，import 导入
  ok INTEGER NOT NULL,
  rev INTEGER NOT NULL DEFAULT 0,
  log TEXT NOT NULL DEFAULT ''
);
"""]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect(path):
    c = sqlite3.connect(path, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


@contextmanager
def open_db(path):
    """用完就关；正常结束提交，出错回滚。"""
    with closing(connect(path)) as c:
        with c:
            yield c


def migrate(path):
    with closing(connect(path)) as c:
        c.execute("PRAGMA journal_mode=WAL")
        done = c.execute("PRAGMA user_version").fetchone()[0]
        for i, sql in enumerate(MIGRATIONS[done:], done + 1):
            c.executescript("BEGIN;" + sql + f"PRAGMA user_version={i};COMMIT;")
