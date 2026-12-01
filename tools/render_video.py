"""field.npy -> 화사한 보색 프레임 PNG (원본과 같은 흰 여백 + 둥근 패널)
usage: python render_video.py FIELD_NPY OUT_DIR   (env: PALETTE=BRIGHT GRAIN=0)"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from extract_field import ramp
import palette as PALS
from palette import PANEL, RADIUS
F = np.load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
pal = ramp(getattr(PALS, os.environ.get("PALETTE", "BRIGHT"))).astype(np.uint8)
GRAIN = float(os.environ.get("GRAIN", "0")) * 255   # 웹 셰이더와 같은 입자 노이즈 (형상값 0..1 기준)
rng = np.random.default_rng(5)
h, w = 814, 614                                   # 원본 화면 녹화 크기
if F.shape[1:] != (h, w):                          # gen_motion.py 결과(패널만, 0.75배) -> 패널 자리에 키워 넣기
    pw, ph = PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]
    full = np.zeros((len(F), h, w), np.uint8)
    for k, f in enumerate(F):
        full[k, PANEL[1]:PANEL[3], PANEL[0]:PANEL[2]] = np.asarray(Image.fromarray(f).resize((pw, ph), Image.BICUBIC))
    F = full
m = Image.new("L", (w, h), 0)
ImageDraw.Draw(m).rounded_rectangle([PANEL[0], PANEL[1], PANEL[2] - 1, PANEL[3] - 1], RADIUS, fill=255)
m = (np.asarray(m, float) / 255)[..., None]
for i, f in enumerate(F):
    if GRAIN:
        n = rng.random(f.shape) + rng.random(f.shape) - 1
        f = np.clip(f + GRAIN * n, 0, 255).round().astype(np.uint8)
    img = pal[f].astype(float) * m + 255 * (1 - m)
    Image.fromarray(img.round().astype(np.uint8)).save(f"{out}/{i+1:04d}.png")
print("frames", len(F))
