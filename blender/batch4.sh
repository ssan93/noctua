#!/bin/sh
# Turntable at the gallery framing (whole niche + rock), 36 angles per watch. Restartable: finished frames are skipped.
cd "$(dirname "$0")/.." || exit 1
mkdir -p renders/v4 logs
for w in ambre aurore sauge maree opera; do
  echo "TURN $w $(date +%T)"
  /opt/homebrew/bin/blender -b -P blender/render.py -- --watch $w --shot turn --frames 36 --samples 128 --out renders/v4 > logs/v4-$w.log 2>&1
  echo "DONE $w $(date +%T) frames=$(ls renders/v4/$w 2>/dev/null | wc -l)"
done
echo ALLDONE
