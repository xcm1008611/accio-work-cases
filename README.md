# Accio Work 中文案例库

给跨境卖家和国际站商家看的 Accio Work 案例库网站：872 个中文案例、7 篇实践指南，加课程、文档、资讯、需求市场、合作五个栏目。带一个小后端，收表单、在后台改内容并一键发布。

在线展示版：https://xcm1008611.github.io/accio-work-cases/ （只有页面，表单和后台要按下面的办法在本机跑）

## 怎么跑

只要 Python 3（页面生成不需要装任何东西）：

```bash
python3 build.py
```

页面生成到 `site/`，用任意静态服务器打开，例如：

```bash
python3 -m http.server 15913 --directory site
```

要用表单和运营后台，再装后端的依赖并启动：

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py create-admin 账号 --name 姓名
ACCIO_SITE=../site .venv/bin/python -m uvicorn app.main:app --port 15915
```

打开 http://localhost:15915/ 看网站，http://localhost:15915/admin/ 进后台。

## 目录

- `content/`：全部内容（案例、指南、栏目、网站设置）
- `sitegen/`、`assets/`、`build.py`：把内容生成成页面
- `backend/`：表单接口和运营后台
- `tools/`：导入官方案例、翻译用的脚本

更细的说明、每次改动的记录见 [说明.md](说明.md)。

案例改写自 Accio Work 官方英文案例库。
