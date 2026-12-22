#!/bin/zsh
# Pulls the Mini's finished frames across, and cuts the film as soon as every shot is complete.
cd "${0:A:h}"
O=../render/out
need=(f_wheel:72 f_screen:60 f_slide:84 f_pen:72 f_wall:132 f_wallpen:60 f_phone:60 f_explode:60 f_hero:72)
while true; do
  rsync -a --include='f_hero/***' --include='f_explode/***' --include='f_phone/***' --include='f_wallpen/***' --include='f_wall/***' --exclude='*' flex@100.86.56.80:mural-rambo/render/out/ $O/ 2>/dev/null
  ok=1
  for n in $need; do d=${n%%:*}; c=${n##*:}; [ "$(ls $O/$d 2>/dev/null | wc -l)" -ge $c ] || ok=0; done
  [ $ok = 1 ] && break
  sleep 30
done
sleep 20   # let the last frame finish writing
python3 build.py && cp wp-3.mp4 ../media/wp-3.mp4 && echo FILM READY $(date +%H:%M:%S)
