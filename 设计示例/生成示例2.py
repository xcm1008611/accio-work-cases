#!/usr/bin/env python3
"""第二批设计示例：丁（门户式）、戊（深色展厅）、己（便当格）、庚（模板市场），外加七版放在一起的对比页 index.html。

用法：python3 生成示例2.py            全部生成
      python3 生成示例2.py d e        只生成丁和戊
甲、乙、丙仍由 生成示例.py 生成；那个脚本会把对比页写回三版，所以它跑完后要再跑一次本脚本。
代码在 gen2/：common.py 是共用零件，d/e/f/g.py 一版一个文件，index.py 是对比页。
"""
import importlib, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
names = [a for a in sys.argv[1:] if a in ("d", "e", "f", "g", "index")] or ["d", "e", "f", "g", "index"]
for n in names:
    importlib.import_module(f"gen2.{n}").build()
print("已生成：" + " ".join(names))
