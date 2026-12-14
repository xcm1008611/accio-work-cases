"""后台账号的命令行工具。

  python manage.py create-admin 账号 [--name 姓名] [--staff]     密码在提示里输入，不会显示
  python manage.py local-test-admin                           只给本机调试用：建一个测试管理员，密码写进 data/本地测试账号.txt
  python manage.py import-content [内容目录]                   把内容文件里的改动收进库（不传就是项目的 content/）。
                                                              直接改了 content/ 里的文件之后要跑一次，不然下次发布会被库里的旧内容盖掉
"""
import argparse
import getpass
import os
import secrets
import sys
from pathlib import Path

from app import content, security
from app.db import migrate, now, open_db

DATA = Path(os.environ.get("ACCIO_DATA") or Path(__file__).parent / "data")


def add(username, name, pw, role):
    DATA.mkdir(parents=True, exist_ok=True)
    path = str(DATA / "accio.db")
    migrate(path)
    with open_db(path) as c:
        if c.execute("SELECT 1 FROM admins WHERE username=?", (username,)).fetchone():
            c.execute("UPDATE admins SET pw_hash=?, active=1 WHERE username=?", (security.hash_password(pw), username))
            return "已有这个账号，密码已重设"
        c.execute("INSERT INTO admins(username,name,pw_hash,role,created_at) VALUES(?,?,?,?,?)",
                  (username, name, security.hash_password(pw), role, now()))
        return "账号已建好"


def main():
    ap = argparse.ArgumentParser(description="后台账号工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create-admin")
    c.add_argument("username")
    c.add_argument("--name", default="")
    c.add_argument("--staff", action="store_true", help="建成普通运营，不能管账号")
    sub.add_parser("local-test-admin")
    i = sub.add_parser("import-content")
    i.add_argument("dir", nargs="?", default=str(Path(__file__).parent.parent / "content"))
    a = ap.parse_args()
    if a.cmd == "import-content":
        DATA.mkdir(parents=True, exist_ok=True)
        migrate(str(DATA / "accio.db"))
        added, changed, probs = content.import_files(str(DATA / "accio.db"), a.dir)
        print(f"新加 {added} 条，更新 {changed} 条")
        for p in probs:
            print("  注意：", p)
        return
    if a.cmd == "create-admin":
        pw = getpass.getpass("密码：")
        if len(pw) < security.MIN_PASSWORD:
            sys.exit(f"密码至少 {security.MIN_PASSWORD} 位")
        if pw != getpass.getpass("再输一遍："):
            sys.exit("两次不一样")
        print(add(a.username, a.name, pw, "staff" if a.staff else "owner"))
    else:
        pw = secrets.token_urlsafe(12)
        print(add("test", "本机测试", pw, "owner"))
        f = DATA / "本地测试账号.txt"
        f.write_text(f"只在本机调试用，上线前删掉这个账号。\n账号：test\n密码：{pw}\n", encoding="utf-8")
        print("账号和密码写在", f)


if __name__ == "__main__":
    main()
