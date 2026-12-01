"""field.npy -> 화사한 보색 프레임 PNG (원본과 같은 흰 여백 + 둥근 패널)"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from extract_field import ramp
from palette import BRIGHT, PANEL, RADIUS
F = np.load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
pal = ramp(BRIGHT).astype(np.uint8)
h, w = F.shape[1:]
m = Image.new("L", (w, h), 0)
ImageDraw.Draw(m).rounded_rectangle([PANEL[0], PANEL[1], PANEL[2] - 1, PANEL[3] - 1], RADIUS, fill=255)
m = (np.asarray(m, float) / 255)[..., None]
for i, f in enumerate(F):
    img = pal[f].astype(float) * m + 255 * (1 - m)
    Image.fromarray(img.round().astype(np.uint8)).save(f"{out}/{i+1:04d}.png")
print("frames", len(F))
