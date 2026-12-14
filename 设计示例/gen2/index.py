"""对比页：七版放在一起。新做的四版在前，之前的三版在后。"""
from .common import out

NEW = [("d", "丁　门户式", "先选手上的事，再看难题、案例和指南。", ""),
       ("e", "戊　深色展厅", "深色底，成品图像展品一样滚动打光。", ""),
       ("f", "己　便当格", "大小不一的圆角格子，一格讲一件事。", ""),
       ("g", "庚　模板市场", "左边筛选，右边一格一个案例，点开照着做。", "")]
OLD = [("a", "甲　官网同款", "柔和青绿渐变、粗黑标题、统一设计的封面。", "已选"),
       ("b", "乙　作品墙", "打开就是满屏成品图，文字很少。", ""),
       ("c", "丙　商业杂志", "大图加宋体标题，像读商业报道。", "")]

CSS = """
body{background:#eceef0;color:#111417}main{max-width:1760px;margin:auto;padding:34px max(16px,2.4vw) 64px}
h1{font-size:28px;font-weight:800;letter-spacing:-.02em}h2{margin-top:34px;font-size:15px;font-weight:600;color:#626970}h1+h2{margin-top:22px}
section{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:26px 22px;margin-top:12px}
h3{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:700}h3 small{padding:1px 9px;border-radius:99px;background:#0c9a6a;color:#fff;font-size:13px;font-weight:600}
p{margin-top:2px;font-size:14px;color:#565d64}
.f{position:relative;margin-top:12px;border-radius:14px;overflow:hidden;background:#fff;aspect-ratio:1440/1600;box-shadow:0 0 0 1px rgba(17,20,23,.06),0 14px 30px -20px rgba(0,0,0,.45);transition:box-shadow .2s,transform .2s}
.f:hover{transform:translateY(-3px);box-shadow:0 0 0 1px rgba(17,20,23,.1),0 26px 40px -24px rgba(0,0,0,.55)}
.f iframe{display:block;border:0;width:1440px;height:1600px;transform-origin:0 0;pointer-events:none}.f a{position:absolute;inset:0}
nav{display:flex;gap:10px;margin-top:12px}nav a{flex:1;padding:9px;border-radius:10px;background:#111417;color:#fff;text-align:center;font-size:15px;font-weight:600}nav a+a{background:#fff;color:#111417}
"""


def item(k, name, desc, tag):
    return (f'<div><h3>{name}{f"<small>{tag}</small>" if tag else ""}</h3><p>{desc}</p>'
            f'<div class="f"><iframe src="{k}-home.html" title="{name}首页预览" tabindex="-1"></iframe><a href="{k}-home.html" aria-label="打开{name}首页"></a></div>'
            f'<nav><a href="{k}-home.html">看首页</a><a href="{k}-case.html">看案例页</a></nav></div>')


def build():
    out("index.html", "案例库设计示例", CSS,
        f'<main><h1>案例库设计示例</h1><h2>新做的四版</h2><section>{"".join(item(*x) for x in NEW)}</section>'
        f'<h2>之前的三版</h2><section>{"".join(item(*x) for x in OLD)}</section></main>',
        "function z(){document.querySelectorAll('.f').forEach(function(f){f.firstChild.style.transform='scale('+f.clientWidth/1440+')'})}z();addEventListener('resize',z)")
