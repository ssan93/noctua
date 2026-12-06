#!/bin/sh
# Turns Blender renders (renders/v2) into web images: turntable frames as WebP, gallery photos as JPEG.
cd "$(dirname "$0")/.." || exit 1
SRC=renders/v2
for w in ${WATCHES:-ambre aurore sauge maree opera}; do
  n=$(ls $SRC/$w/*.png 2>/dev/null | wc -l | tr -d ' ')
  if [ "$n" = "36" ]; then
    mkdir -p img/turn/$w
    for f in $SRC/$w/*.png; do
      cwebp -quiet -q 76 -m 6 "$f" -o img/turn/$w/$(basename "$f" .png).webp
    done
  fi
  [ -f $SRC/$w-niche.png ] && ffmpeg -v error -y -i $SRC/$w-niche.png -q:v 3 img/$w-niche.jpg
  [ -f $SRC/$w-macro.png ] && ffmpeg -v error -y -i $SRC/$w-macro.png -vf "crop=854:1400:273:0,scale=1000:-1" -q:v 3 img/$w-macro.jpg
  echo "$w: $n frames, $(du -sh img/turn/$w 2>/dev/null | cut -f1)"
done
