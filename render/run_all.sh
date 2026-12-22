#!/bin/zsh
# Renders every still, then every film shot. Safe to re-run: finished film frames are skipped.
B="/Applications/Blender 4.5.app/Contents/MacOS/Blender"
cd "${0:A:h}"
r(){ "$B" -b --factory-startup -P scene.py -- "$@" 2>&1 | grep -E "^done|Error|Traceback|line [0-9]+"; }
for s in hero front detail pen wall; do r $s still; done
for s in dark exploded array; do r $s still; done
for s in f_wheel f_screen f_slide f_pen f_wall f_explode f_hero f_array; do r $s anim; done
echo ALL DONE
