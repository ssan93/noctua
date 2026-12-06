#!/bin/sh
# Gallery niches carved into cave rock, plus the matching cave walls. Restartable.
cd "$(dirname "$0")/.." || exit 1
mkdir -p renders/v3 logs
for w in ambre aurore sauge maree opera; do
  [ -f renders/v3/$w-niche.png ] || /opt/homebrew/bin/blender -b -P blender/render.py -- --watch $w --shot niche --samples 192 --out renders/v3 > logs/v3-$w.log 2>&1
  echo "NICHE $w $(date +%T)"
done
[ -f renders/v3/cave-desk.png ] || /opt/homebrew/bin/blender -b -P blender/wall.py -- --w 2400 --h 1500 --out renders/v3/cave-desk.png > logs/v3-wall.log 2>&1
[ -f renders/v3/cave-phone.png ] || /opt/homebrew/bin/blender -b -P blender/wall.py -- --w 1200 --h 2400 --out renders/v3/cave-phone.png >> logs/v3-wall.log 2>&1
echo ALLDONE
