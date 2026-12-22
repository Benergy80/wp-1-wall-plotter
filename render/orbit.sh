#!/bin/zsh
# The orbit from the front (the Mini renders it from the back), then the exploded still and the dark wheel shot again.
B="/Applications/Blender 4.5.app/Contents/MacOS/Blender"
cd "${0:A:h}"
r(){ "$B" -b --factory-startup -P scene.py -- "$@" 2>&1 | grep -E "^done|Error|Traceback"; }
r f_orbit anim &
P=$!
while kill -0 $P 2>/dev/null; do
  rsync -a --include='f_orbit/***' --exclude='*' flex@100.86.56.80:mural-rambo/render/out/ out/ 2>/dev/null
  [ "$(ls out/f_orbit 2>/dev/null | wc -l)" -ge 264 ] && { pkill -f "scene.py -- f_orbit"; break; }
  sleep 20
done
sleep 15
rsync -a --include='f_orbit/***' --exclude='*' flex@100.86.56.80:mural-rambo/render/out/ out/ 2>/dev/null
ssh -o BatchMode=yes flex@100.86.56.80 'pkill -f "scene.py -- f_orbit"'
echo ORBIT FRAMES $(ls out/f_orbit | wc -l) $(date +%H:%M:%S)
