"""field.npy -> 웹용 아틀라스. 패널만 잘라 살짝 부드럽게 줄인 뒤 RGB 채널마다 프레임 1장씩(3장/타일) 담는다.
usage: python build_atlas.py FIELD_NPY OUT_DIR   (env: SCALE=0.75 BLUR=0.8 COLS=9 ROWS=5)"""
import sys, os, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(__file__))
from palette import PANEL, BRIGHT

SCALE = float(os.environ.get("SCALE", "0.75"))
BLUR = float(os.environ.get("BLUR", "0.8"))
COLS = int(os.environ.get("COLS", "9"))
ROWS = int(os.environ.get("ROWS", "5"))

F = np.load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
x0, y0, x1, y1 = PANEL
F = F[:, y0:y1, x0:x1]
nh, nw = round(F.shape[1] * SCALE), round(F.shape[2] * SCALE)

def prep(f):
    g = gaussian_filter(f.astype(np.float32), BLUR)
    g = np.asarray(Image.fromarray(g, mode="F").resize((nw, nh), Image.LANCZOS))
    return g.clip(0, 255).round().astype(np.uint8)

F = np.stack([prep(f) for f in F])
n, h, w = F.shape
per_tex = COLS * ROWS * 3
files = []
for t in range(0, n, per_tex):
    chunk = F[t:t + per_tex]
    tiles = -(-len(chunk) // 3)
    used_rows = -(-tiles // COLS)
    atlas = np.zeros((used_rows * h, COLS * w, 3), np.uint8)
    for j in range(len(chunk)):
        tile, ch = divmod(j, 3)
        r, c = divmod(tile, COLS)
        atlas[r*h:(r+1)*h, c*w:(c+1)*w, ch] = chunk[j]
    name = f"field{t // per_tex}.webp"
    Image.fromarray(atlas).save(f"{out}/{name}", lossless=True, quality=100, method=6)
    files.append(name)
meta = dict(frames=n, fps=30, w=w, h=h, cols=COLS, perTex=per_tex, files=files,
            atlasW=COLS * w, palette=[[t, list(c)] for t, c in BRIGHT])
json.dump(meta, open(f"{out}/field.json", "w"))
print(meta["files"], [os.path.getsize(f"{out}/{f}") // 1024 for f in files], "KB", w, h)
