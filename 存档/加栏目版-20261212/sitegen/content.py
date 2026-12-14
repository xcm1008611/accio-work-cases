"""读 content/ 里的内容，检查字段、排好顺序。页面模块只从这里拿数据。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT, ASSETS, OUT = ROOT / "content", ROOT / "assets", ROOT / "site"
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

GUIDES = sorted((g for g in _load("guides") if g.get("stage") in STAGES), key=lambda g: STAGE_ORDER.index(g["stage"]))
GUIDE_BY_STAGE = {g["stage"]: g for g in GUIDES}

# 官方英文库全量（tools/import_official.py 生成），去掉已经有中文全文的
_off = OFF_DIR / "all.json"
OFFICIAL = [o for o in (json.loads(_off.read_text(encoding="utf-8")) if _off.exists() else []) if o["s"] not in BY_SLUG]
TOTAL = len(CASES) + len(OFFICIAL)


def stage_total(st):
    return sum(c["stage"] == st for c in CASES) + sum(o["st"] == st for o in OFFICIAL)


def take_turns(cols):
    """几列轮流各出一个，避免列表第一屏全是同一个环节。"""
    return [x[i] for i in range(max(map(len, cols), default=0)) for x in cols if i < len(x)]
