import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ["ACCIO_DATA"] = tempfile.mkdtemp()      # app.main 一导入就会建库，别碰真的 data/
os.environ.pop("ACCIO_SITE", None)
