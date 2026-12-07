#!/bin/zsh
# go.sh script.py entita...
s=$1; shift
for e in "$@"; do
  /Applications/Blender.app/Contents/MacOS/Blender -b -P $s -- ${O:-new} $e 2>&1 | grep -E "Error|Traceback|File \"/priv"
  /Users/meroving/src/factorio-mod/tools/.venv/bin/python compose.py ${O:-new} $e 2>&1 | tail -1
done
