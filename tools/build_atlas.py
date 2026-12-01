"""형상값(field) -> 웹용 아틀라스 assets/<NAME>.webp + <NAME>.json
RGB 채널마다 프레임 1장씩(3장/타일) 담는다.
- 원본에서 추출한 field(814x614 화면 크기)는 패널만 잘라 살짝 부드럽게 0.75배로 줄인다.
- gen_motion.py가 만든 field(이미 596x447)는 그대로 쓴다.
usage: python build_atlas.py FIELD_NPY OUT_DIR NAME   (env: SCALE=0.75 BLUR=0.8 COLS=9 PALETTE=BRIGHT GRAIN=0)
- PALETTE: palette.py의 팔레트 이름, GRAIN: 웹에서 화면 해상도로 입히는 입자 노이즈 세기(형상값 0..1 기준)"""
import sys, os, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(__file__))
import palette as PALS
from palette import PANEL

SCALE = float(os.environ.get("SCALE", "0.75"))
BLUR = float(os.environ.get("BLUR", "0.8"))
COLS = int(os.environ.get("COLS", "9"))
PAL = os.environ.get("PALETTE", "BRIGHT")
GRAIN = float(os.environ.get("GRAIN", "0"))

F = np.load(sys.argv[1]); out = sys.argv[2]; name = sys.argv[3]
os.makedirs(out, exist_ok=True)
x0, y0, x1, y1 = PANEL
nh, nw = round((y1 - y0) * SCALE), round((x1 - x0) * SCALE)

if F.shape[1:] != (nh, nw):          # 원본 화면 녹화에서 추출한 것
    F = F[:, y0:y1, x0:x1]
    def prep(f):
        g = gaussian_filter(f.astype(np.float32), BLUR)
        g = np.asarray(Image.fromarray(g, mode="F").resize((nw, nh), Image.LANCZOS))
        return g.clip(0, 255).round().astype(np.uint8)
    F = np.stack([prep(f) for f in F])

n, h, w = F.shape
tiles = -(-n // 3); rows = -(-tiles // COLS)
atlas = np.zeros((rows * h, COLS * w, 3), np.uint8)
for j in range(n):
    tile, ch = divmod(j, 3)
    r, c = divmod(tile, COLS)
    atlas[r*h:(r+1)*h, c*w:(c+1)*w, ch] = F[j]
Image.fromarray(atlas).save(f"{out}/{name}.webp", lossless=True, quality=100, method=6)
stops = getattr(PALS, PAL)
meta = dict(name=name, frames=n, fps=30, w=w, h=h, cols=COLS, file=f"{name}.webp",
            palette=[[t, list(c)] for t, c in stops], grain=GRAIN)
json.dump(meta, open(f"{out}/{name}.json", "w"))
print(name, atlas.shape, os.path.getsize(f"{out}/{name}.webp") // 1024, "KB")
