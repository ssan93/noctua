#!/bin/sh
# Turntable frames at gallery framing (renders/v4) -> img/spin/<watch>/NN.webp
cd "$(dirname "$0")/.." || exit 1
for w in ${WATCHES:-ambre aurore sauge maree opera}; do
  n=$(ls renders/v4/$w/*.png 2>/dev/null | wc -l | tr -d ' ')
  [ "$n" = "36" ] || { echo "$w: only $n frames"; continue; }
  mkdir -p img/spin/$w
  for f in renders/v4/$w/*.png; do cwebp -quiet -q 68 -m 6 -resize 1100 0 "$f" -o img/spin/$w/$(basename "$f" .png).webp; done
  echo "$w: $(du -sh img/spin/$w | cut -f1)"
done
