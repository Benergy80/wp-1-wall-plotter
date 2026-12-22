#!/bin/zsh
# The Mini renders f_explode and f_hero, and the film uses a still for the grid, so stop the main queue once f_wall is done.
cd "${0:A:h}"
while [ "$(ls out/f_wall 2>/dev/null | wc -l)" -lt 132 ]; do sleep 15; done
sleep 5
pkill -f run_all.sh; pkill -f "scene.py -- f_explode"
echo stopped main queue at $(date +%H:%M:%S)
