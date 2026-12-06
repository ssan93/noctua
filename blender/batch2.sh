#!/bin/sh
# Turntable frames + gallery photos for every watch, on the GPU. Restartable: finished images are skipped.
cd "$(dirname "$0")/.." || exit 1
OUT=renders/v2; mkdir -p $OUT logs
for w in ${WATCHES:-ambre aurore sauge maree opera}; do
  echo "TURN $w $(date +%T)"
  /opt/homebrew/bin/blender -b -P blender/render.py -- --watch $w --shot turn --frames 36 --samples 128 --out $OUT > logs/v2-$w-turn.log 2>&1
  for s in niche macro; do
    [ -f $OUT/$w-$s.png ] || /opt/homebrew/bin/blender -b -P blender/render.py -- --watch $w --shot $s --samples 192 --out $OUT > logs/v2-$w-$s.log 2>&1
  done
  echo "DONE $w $(date +%T) frames=$(ls $OUT/$w 2>/dev/null | wc -l)"
done
echo ALLDONE
