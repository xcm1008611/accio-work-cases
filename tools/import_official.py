#!/usr/bin/env python3
"""把官方英文案例库列表页里的全部案例导入 content/official/。

用法：python3 tools/import_official.py <官方列表页.html> [译文目录]
- 官方列表页：把 https://www.accio.com/wow/usecase-index.html 另存下来的 HTML。
- 译文目录（可选，默认 content/official/zh）：里面的 out_*.txt 每行是 “编号|中文标题|环节|行业|平台”，编号是案例在列表页数据里的序号。
没有译文的案例先用英文标题，环节按官方智能体类别粗分。
content/official/exclude.txt 里每行一个案例名（网址里 usecase- 后面那段），列进去的不导入。
"""
import sys, json, html, base64, hashlib, glob, shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "official"
THUMBS = OUT / "thumbs"
STAGES = {"research", "listing", "visual", "inquiry", "ops", "growth", "supply", "other"}
BY_AGENT = {"design-expert": "visual", "alibaba-seller": "listing", "sourcing-expert": "supply", "sales-closer": "inquiry",
            "store-builder": "growth", "seo-geo": "growth", "amazon-specialist": "listing", "accio-assistant": "other"}
# 这些环节的缩略图多是后台或聊天截图，可能带买家信息，不显示
NO_THUMB = {"inquiry", "ops", "other"}


def grab(src, name):
    i = src.find(f"var {name} = ")
    return json.JSONDecoder().raw_decode(src[i + len(name) + 7:])[0]


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
    raw, thumbs = grab(src, "RAW_DATA"), grab(src, "THUMBS")
    zh = {}
    zh_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT / "zh"
    if zh_dir.exists():
        for f in sorted(glob.glob(str(zh_dir / "out_*.txt"))):
            for line in open(f, encoding="utf-8"):
                r = line.rstrip("\n").split("|")
                if len(r) == 5 and r[0].isdigit() and r[2] in STAGES and r[1].strip():
                    zh[int(r[0])] = r
    if THUMBS.exists():
        shutil.rmtree(THUMBS)
    THUMBS.mkdir(parents=True)
    # 官方给很多案例配的是同一张通用配图，重复用过的不要，只留案例自己的图
    used = Counter(d.get("u") for d in raw if d.get("u"))
    skip = {x.strip() for x in (OUT / "exclude.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")} \
        if (OUT / "exclude.txt").exists() else set()
    items, n_img = [], 0
    for i, d in enumerate(raw):
        if d["s"].replace("usecase-", "", 1) in skip:
            continue
        z = zh.get(i)
        stage = z[2] if z else BY_AGENT.get(d.get("g"), "other")
        u, img = d.get("u") or "", ""
        if stage not in NO_THUMB and u and used[u] == 1:
            data = thumbs.get(u[1:]) if u.startswith("@") else u
            if data and data.startswith("data:image/"):
                head, b64 = data.split(",", 1)
                ext = "webp" if "webp" in head else "png" if "png" in head else "jpg"
                name = hashlib.md5(b64[:4000].encode()).hexdigest()[:12] + "." + ext
                p = THUMBS / name
                if not p.exists():
                    p.write_bytes(base64.b64decode(b64))
                img = "thumbs/" + name
            elif data and data.startswith("http"):
                img = data
        n_img += bool(img)
        h = d["h"] if d["h"].startswith("http") else "https://www.accio.com" + d["h"]
        items.append({"s": d["s"].replace("usecase-", "", 1), "h": h, "e": html.unescape(d["t"]), "t": z[1].strip() if z else "",
                      "g": d.get("g") or "accio-assistant", "st": stage, "ind": z[3] if z else "其他",
                      "pl": [p for p in (z[4].split(",") if z else []) if p], "img": img})
    (OUT / "all.json").write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"导入 {len(items)} 个案例，其中有中文标题 {sum(1 for x in items if x['t'])} 个，带缩略图 {n_img} 个 → {OUT}")


if __name__ == "__main__":
    main()
