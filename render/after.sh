#!/bin/zsh
# after run_all.sh: stills with the new marker, the dark wheel shot again (it was rendered with the old marker), then the orbit
B="/Applications/Blender 4.5.app/Contents/MacOS/Blender"
cd "${0:A:h}"
while pgrep -f run_all.sh >/dev/null; do sleep 10; done
r(){ "$B" -b --factory-startup -P scene.py -- "$@" 2>&1 | grep -E "^done|Error|Traceback"; }
for s in hero front detail pen wall wall_wide wall_low wall_pen phone; do r $s still; done
for s in dark exploded array; do r $s still; done
rm -rf out/f_wheel out/f_screen; r f_wheel anim; r f_screen anim
r f_orbit anim
echo AFTER DONE
