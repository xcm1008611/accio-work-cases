#!/usr/bin/env python3
"""把 content/ 里的内容生成成 site/ 下的静态网页。用法：python3 build.py

加内容：往 content/cases/ 或 content/guides/ 放一个 JSON，再跑一次。
改版式：页面结构在 sitegen/pages/，公共零件在 sitegen/ui.py，样式在 assets/css/，脚本在 assets/js/。
"""
from sitegen.main import main

if __name__ == "__main__":
    main()
