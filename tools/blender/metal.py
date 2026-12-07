"""Punto d'ingresso delle entita in metallo:  blender -b -P tools/blender/metal.py -- OUT NOME [--preview]"""
import importlib
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metal_run as mr  # noqa: E402

NAME = mr.ARGS[1]
done = False
try:
    for lot in ("metal_lotto1", "metal_lotto2", "metal_lotto3", "metal_lotto4", "metal_lotto5", "metal_lotto6", "metal_lotto7"):
        if not os.path.exists(os.path.join(mr.HERE, lot + ".py")):
            continue
        mod = importlib.import_module(lot)
        if NAME in mod.SPECS:
            s = mod.SPECS[NAME]
            s["run"](NAME) if "run" in s else mr.run(NAME, s)
            done = True
            break
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)                                  # blender -P non esce con errore da solo
if not done:
    print("entita sconosciuta:", NAME)
    os._exit(2)
