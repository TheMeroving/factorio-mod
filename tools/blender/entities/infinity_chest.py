"""infinity-chest: modulo di stoccaggio 1x1, variante "infinity" (vedi tools/blender/storage_common.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storage_common  # noqa: E402

storage_common.render_module("infinity-chest", "infinity", sys.argv[sys.argv.index("--") + 1])
