#!/bin/sh
# Renders every watch, both shots. Skips images that already exist. Survives the terminal closing (run with nohup).
cd "$(dirname "$0")/.." || exit 1
SAMPLES=${SAMPLES:-256}; SCALE=${SCALE:-100}; OUT=${OUT:-renders}; WATCHES=${WATCHES:-"ambre aurore sauge maree opera"}; SHOTS=${SHOTS:-"niche macro"}
for w in $WATCHES; do for s in $SHOTS; do
  [ -f "$OUT/$w-$s.png" ] && continue
  echo "START $w $s $(date +%T)"
  /opt/homebrew/bin/blender -b -P blender/render.py -- --watch $w --shot $s --samples $SAMPLES --scale $SCALE $EXTRA --out "$OUT" > "logs/$w-$s.log" 2>&1
  echo "DONE $w $s $(date +%T) exit=$?"
done; done
echo ALLDONE
