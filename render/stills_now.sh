#!/bin/zsh
# The stills that still show the old black pen, rendered now alongside the film, then put on the page.
B="/Applications/Blender 4.5.app/Contents/MacOS/Blender"
cd "${0:A:h}"
r(){ "$B" -b --factory-startup -P scene.py -- "$@" 2>&1 | grep -E "^done|Error|Traceback"; }
for s in front detail wall dark exploded array; do r $s still; done
cd vectary && for n in front detail; do python3 compose.py ../out/$n.png ../out/${n}_product.png enhanced/$n.img $n 2>&1 | grep alignment; done
cd ../.. && python3 - <<'PY'
from PIL import Image
import os
def save(src, name, w=2000, q=86):
    im=Image.open(src).convert('RGB'); im=im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    im.save(os.path.join('media',name), quality=q, optimize=True, progressive=True)
for n in ('front','detail'): save(f'render/vectary/final/{n}.jpg', n+'.jpg')
for n in ('wall','dark','array'): save(f'render/out/{n}.png', n+'.jpg')
save('render/out/exploded.png','exploded.jpg', w=1500)
PY
echo STILLS READY $(date +%H:%M:%S)
