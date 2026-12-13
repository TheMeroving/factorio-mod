#!/bin/zsh
# Crea build/<nome>_<versione>.zip per il portale dei mod (mods.factorio.com).
# Contiene solo i file del repository che servono al gioco: niente strumenti, test, documenti
# e metadati degli sprite (.json). Prende i file registrati in git (anche solo aggiunti con git add).
set -e
cd "$(dirname "$0")/.."
NAME=$(python3 -c "import json; print(json.load(open('info.json'))['name'])")
VER=$(python3 -c "import json; print(json.load(open('info.json'))['version'])")
DIR="${NAME}_${VER}"
OUT="build/$DIR.zip"
STAGE=$(mktemp -d)
mkdir -p build "$STAGE/$DIR"
git ls-files -c -- info.json changelog.txt thumbnail.png LICENSE README.md \
    data.lua data-final-fixes.lua control.lua locale prototypes scripts graphics \
  | grep -v '\.json$' | grep -vx 'info.json' > "$STAGE/list"
echo info.json >> "$STAGE/list"
rsync -a --files-from="$STAGE/list" . "$STAGE/$DIR/"
rm -f "$OUT"
(cd "$STAGE" && zip -qrX "$OLDPWD/$OUT" "$DIR")
rm -rf "$STAGE"
echo "$OUT: $(unzip -l "$OUT" | tail -1 | awk '{print $2}') file, $(du -h "$OUT" | cut -f1)"
