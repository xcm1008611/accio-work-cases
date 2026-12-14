"""读 content/ 里的内容，检查字段、排好顺序。页面模块只从这里拿数据。"""
import json
import os
from pathlib import Path

from .scenes import NAMES as SCENE_NAMES, REST, SCENES, scene

ROOT = Path(__file__).resolve().parent.parent
# 后台点“发布”时会换一套目录来生成（backend/app/content.py），平时手动跑就是 content/ → site/
CONTENT = Path(os.environ.get("ACCIO_CONTENT") or ROOT / "content")
OUT = Path(os.environ.get("ACCIO_OUT") or ROOT / "site")
ASSETS = ROOT / "assets"
OFF_DIR = CONTENT / "official"

SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
HUB = json.loads((CONTENT / "hub.json").read_text(encoding="utf-8"))  # 课程、文档、资讯、需求市场、合作
STAGES = {s["id"]: s for s in SITE["stages"]}
STAGE_ORDER = [s["id"] for s in SITE["stages"]]
ALL_STAGES = STAGE_ORDER + ["other"]
STAGE_SHORT = {**{s["id"]: s["short"] for s in SITE["stages"]}, "other": "其他"}
ROLES = SITE["roles"]
warnings = []


def _load(dirname):
    items = []
    for p in sorted((CONTENT / dirname).glob("*.json")):
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as ex:
            warnings.append(f"{p.name}: {ex}")
    return items


def _check(c):
    for k in ("slug", "stage", "title", "summary", "role", "industry", "steps"):
        if not c.get(k):
            warnings.append(f"案例 {c.get('slug')} 缺字段 {k}")
    if c.get("stage") not in STAGES:
        warnings.append(f"案例 {c.get('slug')} 环节不认识：{c.get('stage')}")
    if c.get("role") not in ROLES:
        warnings.append(f"案例 {c.get('slug')} 身份不在名单：{c.get('role')}")


CASES = _load("cases")
for _c in CASES:
    _check(_c)
CASES = [c for c in CASES if c.get("stage") in STAGES and c.get("slug")]
# batch：第一批精选排前面，后来补的排后面；同一批里有图的在前
CASES.sort(key=lambda c: (STAGE_ORDER.index(c["stage"]), c.get("batch", 1), -len(c.get("images") or []), c["slug"]))
BY_SLUG = {c["slug"]: c for c in CASES}
for _c in CASES:  # 细分场景：JSON 里写了 scene 的以写的为准，没写的按标题归
    _c["scene"] = scene(_c["stage"], _c["title"], _c["slug"], fixed=_c.get("scene"))

GUIDES = sorted((g for g in _load("guides") if g.get("stage") in STAGES), key=lambda g: STAGE_ORDER.index(g["stage"]))
GUIDE_BY_STAGE = {g["stage"]: g for g in GUIDES}

# 官方英文库全量（tools/import_official.py 生成），去掉已经有中文全文的。
# 只有英文原文的案例现在不放进网站：site.json 的 english_cases 是 false。改成 true 再生成就又列出来。
_off = OFF_DIR / "all.json"
_show_en = SITE.get("english_cases", True) and _off.exists()
OFFICIAL = [o for o in (json.loads(_off.read_text(encoding="utf-8")) if _show_en else []) if o["s"] not in BY_SLUG]
for _o in OFFICIAL:
    _o["sc"] = scene(_o["st"], _o["t"], _o["e"])
TOTAL = len(CASES) + len(OFFICIAL)


def scene_name(stage, sc):
    """细分场景的名字；“综合”和不细分的环节返回空，页面上就不显示。"""
    return "" if sc == REST[0] else SCENE_NAMES.get(stage, {}).get(sc, "")


def scenes_of(stage):
    """这个环节下有案例的细分场景：[(id, 名字, 个数)]，案例多的在前，“综合”在最后。"""
    n = {}
    for sc in [c["scene"] for c in CASES if c["stage"] == stage] + [o["sc"] for o in OFFICIAL if o["st"] == stage]:
        n[sc] = n.get(sc, 0) + 1
    return sorted(((i, name, n[i]) for i, name in SCENES.get(stage, []) if n.get(i)), key=lambda x: (x[0] == REST[0], -x[2]))


def stage_total(st):
    return sum(c["stage"] == st for c in CASES) + sum(o["st"] == st for o in OFFICIAL)


def take_turns(cols):
    """几列轮流各出一个，避免列表第一屏全是同一个环节。"""
    return [x[i] for i in range(max(map(len, cols), default=0)) for x in cols if i < len(x)]
