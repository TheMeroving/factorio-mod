#!/bin/zsh
# Rigenera modello, render e sprite sheet di un'entita.
#   tools/build_entity.sh assembling-machine-1 [--preview]
set -e
cd "$(dirname "$0")/.."
NAME="$1"; shift
SCRIPT="tools/blender/entities/${NAME//-/_}.py"
EXTRA=()
# entita in metallo (lotti 1-4): schede in tools/blender/metal_lotto*.py
if tools/.venv/bin/python tools/sheets/metal_names.py "$NAME"; then SCRIPT="tools/blender/metal.py"; EXTRA=("$NAME"); fi
mkdir -p build
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
PY="tools/.venv/bin/python"
if [[ "$1" == "--preview" ]]; then
  OUT="build/$NAME/preview"
  "$BLENDER" -b -P "$SCRIPT" -- "$OUT" $EXTRA --preview > "build/$NAME-blender.log" 2>&1
  "$PY" tools/sheets/preview.py "$OUT" "build/$NAME/preview.png"
  "$PY" tools/sheets/preview.py "$OUT" "build/$NAME/preview-night.png" --night
  echo "anteprima: build/$NAME/preview.png"
  exit 0
fi
OUT="build/$NAME/frames"
rm -rf "$OUT"
"$BLENDER" -b -P "$SCRIPT" -- "$OUT" $EXTRA > "build/$NAME-blender.log" 2>&1 || { tail -20 "build/$NAME-blender.log"; exit 1; }
"$PY" tools/sheets/build_sheet.py "$OUT" "graphics/entity/$NAME"
"$PY" tools/sheets/preview.py "$OUT" "build/$NAME/preview.png"
"$PY" tools/sheets/group_icons.py
