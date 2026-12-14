"""清空 site/ 再重新生成。"""
import shutil

from .content import ASSETS, CASES, GUIDES, OUT, TOTAL, warnings
from .pages import case, guides, home, hub, library, start

CSS = ("base", "components", "pages")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("cases", "guides", "assets"):
        (OUT / d).mkdir(parents=True)
    shutil.copytree(ASSETS / "js", OUT / "assets/js")
    for f in ASSETS.glob("*.svg"):
        shutil.copy2(f, OUT / "assets")
    (OUT / "assets/style.css").write_text("\n".join((ASSETS / f"css/{n}.css").read_text(encoding="utf-8") for n in CSS), encoding="utf-8")
    for p in (home, library, guides, start, hub, case):
        for path, html in p.build().items():
            (OUT / path).write_text(html, encoding="utf-8")
    more = f"（加上只有英文原文的，案例库共 {TOTAL:,} 个）" if TOTAL > len(CASES) else ""
    print(f"已生成：{len(CASES)} 个中文全文案例{more}，{len(GUIDES)} 篇指南 → {OUT}")
    for w in warnings:
        print("  注意：", w)
