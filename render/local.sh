#!/bin/zsh
# The MacBook's share. Finished film frames are skipped, so this is safe to run again.
B="/Applications/Blender 4.5.app/Contents/MacOS/Blender"
cd "${0:A:h}"
r(){ "$B" -b --factory-startup -P scene.py -- "$@" 2>&1 | grep -E "^done|Error|Traceback"; }
for s in hero pen; do r $s still; done
for s in f_slide f_pen f_wall f_wallpen; do r $s anim; done
for s in wall_wide wall_low wall_pen phone; do r $s still; done

rm -rf out/f_wheel; r f_wheel anim
r f_orbit anim
echo LOCAL DONE
