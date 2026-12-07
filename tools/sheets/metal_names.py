"""Esce con 0 se il nome e un'entita in metallo (schede in tools/blender/metal_lotto*.py)."""
import glob
import os
import re
import sys

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender")
src = "".join(open(f).read() for f in glob.glob(os.path.join(here, "metal_lotto*.py")))
name = sys.argv[1]
ok = re.search(rf'["\']{re.escape(name)}["\'](\] =|:|, )', src) or (name.startswith("assembling-machine-"))
sys.exit(0 if ok else 1)
