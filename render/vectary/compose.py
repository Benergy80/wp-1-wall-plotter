"""Put the true case back over Vectary's enhanced picture (copied from the bag-shelf loft job, Nov 2 2026).

    python3 -I compose.py <variant> <enhanced.jpg>                      ->  final/<variant>_loft.jpg, final/<variant>_check.jpg
    python3 -I compose.py <full.png> <shelf.png> <enhanced.jpg> <name>  ->  final/<name>_loft.jpg, final/<name>_check.jpg

Vectary's "Enhance 3D render" keeps the camera and the room's layout but repaints materials and can redraw the product.
So: align the enhanced picture to the Blender frame (ECC, affine), match the shelf pass to it with one global exposure and
white balance (from the room, the shelf left out), and lay the shelf pass (rendered in the same room, so its reflections
belong there) on top with a soft edge. The check image shows Blender | enhanced | final side by side.
"""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) == 3:                     # compose.py <variant> <enhanced>      (renders/<variant>_full.png and _shelf.png)
    variant, enh_path = sys.argv[1], sys.argv[2]
    full_path, shelf_path = (os.path.join(HERE, "renders", f"{variant}_{x}.png") for x in ("full", "shelf"))
else:                                      # compose.py <full.png> <shelf.png> <enhanced> <name>
    full_path, shelf_path, enh_path, variant = sys.argv[1:5]
full = cv2.imread(full_path, cv2.IMREAD_COLOR).astype(np.float32) / 255
shelf = cv2.imread(shelf_path, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
enh = cv2.imread(enh_path, cv2.IMREAD_COLOR).astype(np.float32) / 255
H, W = full.shape[:2]
enh = cv2.resize(enh, (W, H), interpolation=cv2.INTER_AREA if enh.shape[1] > W else cv2.INTER_CUBIC)
alpha = shelf[..., 3:4]

# 1. align: affine ECC on blurred grey, the shelf masked out (it's what the AI may have redrawn)
g_full = cv2.GaussianBlur(cv2.cvtColor(full, cv2.COLOR_BGR2GRAY), (0, 0), 2)
g_enh = cv2.GaussianBlur(cv2.cvtColor(enh, cv2.COLOR_BGR2GRAY), (0, 0), 2)
room = (cv2.dilate((alpha[..., 0] > 0.02).astype(np.uint8), np.ones((41, 41), np.uint8)) == 0).astype(np.uint8)
def ecc(mask):
    """coarse-to-fine affine ECC (1/4, 1/2, full); None if it doesn't converge"""
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        for sc in (0.25, 0.5, 1.0):
            a, b = (cv2.resize(x, None, fx=sc, fy=sc) for x in (g_full, g_enh))
            m = None if mask is None else cv2.resize(mask, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
            w = warp.copy(); w[:, 2] *= sc
            cc, w = cv2.findTransformECC(a, b, w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), m, 5)
            warp = w.copy(); warp[:, 2] /= sc
    except cv2.error:
        return None
    return cc, warp

def plausible(r):
    # Enhance keeps the camera: a real correction is a few px. Close-ups on a flat wall or bokeh give the room-only fit nothing
    # to hold (Nov 1: day_top went 167 px, day_leaf scaled 0.93, and the true shelf landed beside the AI's own copy).
    if r is None: return False
    w = r[1]
    return np.hypot(w[0, 2], w[1, 2]) < 20 and abs(np.sqrt(abs(np.linalg.det(w[:, :2]))) - 1) < 0.02

how = "room"; r = ecc(room)
if not plausible(r):
    how = "whole frame"; r = ecc(None)
if not plausible(r):
    how = "identity"; r = (float("nan"), np.eye(2, 3, dtype=np.float32))
cc, warp = r
enh = cv2.warpAffine(enh, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
shift = np.hypot(warp[0, 2], warp[1, 2]); scale = np.sqrt(abs(np.linalg.det(warp[:, :2])))
print(f"{variant}: alignment ({how}) cc {cc:.3f}, shift {shift:.1f} px, scale {scale:.4f}")

# 2. one exposure + white balance for the shelf, from the room (the enhanced picture's light over Blender's)
m = room.astype(bool)
gain = np.array([np.median(enh[..., c][m]) / max(1e-4, np.median(full[..., c][m])) for c in range(3)])
# exposure follows the enhanced room; colour only a touch (a white object stays white in a warmer room), Nov 3
gain = np.clip(gain.mean(), 0.7, 1.4) * (1 + np.clip(gain / gain.mean() - 1, -0.04, 0.04))
print(f"{variant}: shelf gain (B,G,R) {np.round(gain, 3)}")
sh = np.clip(shelf[..., :3] * gain, 0, 1)

# 3. the true shelf over the enhanced room, soft-edged
a = cv2.GaussianBlur(alpha, (0, 0), 0.8)[..., None] if alpha.ndim == 3 else cv2.GaussianBlur(alpha, (0, 0), 0.8)
a = a.reshape(H, W, 1)
out = enh * (1 - a) + sh * a
os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
cv2.imwrite(os.path.join(HERE, "final", f"{variant}.jpg"), np.clip(out * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
row = np.concatenate([cv2.resize(x, (W // 3, H // 3)) for x in (full, enh, out)], axis=1)
cv2.imwrite(os.path.join(HERE, "final", f"{variant}_check.jpg"), np.clip(row * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
print("wrote", os.path.join("final", f"{variant}.jpg"))
