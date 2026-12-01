"""원본 영상 프레임(PNG) -> 색을 거꾸로 읽어 0~1 형상값(field) 추출.
usage: python extract_field.py IN_DIR OUT_NPY"""
import sys, glob, numpy as np
from PIL import Image

# 원본 색 띠(바탕 -> 번짐 -> 주황 -> 빨강), 위치 t
STOPS = [
    (0.00, (48, 20, 18)), (0.12, (66, 23, 24)), (0.25, (78, 30, 43)),
    (0.38, (89, 58, 92)), (0.50, (104, 104, 124)), (0.62, (156, 154, 132)),
    (0.74, (212, 105, 62)), (0.86, (220, 62, 30)), (1.00, (198, 30, 18)),
]
N = 256

def ramp(stops, n=N):
    ts = np.array([s[0] for s in stops]); cs = np.array([s[1] for s in stops], float)
    t = np.linspace(0, 1, n)
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], 1)

def build_lut(pal):
    q = np.arange(0, 256, 4) + 2  # 64 levels
    R, G, B = np.meshgrid(q, q, q, indexing="ij")
    cube = np.stack([R, G, B], -1).reshape(-1, 3).astype(float)
    best = np.zeros(len(cube), np.int32); bd = np.full(len(cube), 1e18)
    for i, c in enumerate(pal):
        d = ((cube - c) ** 2).sum(1)
        m = d < bd; bd[m] = d[m]; best[m] = i
    return best.reshape(64, 64, 64)

if __name__ == "__main__":
    pal = ramp(STOPS); lut = build_lut(pal)
    files = sorted(glob.glob(sys.argv[1] + "/*.png"))
    out = []; err = []
    for f in files:
        a = np.asarray(Image.open(f).convert("RGB"))
        idx = lut[a[..., 0] >> 2, a[..., 1] >> 2, a[..., 2] >> 2]
        out.append(idx.astype(np.uint8))
        err.append(np.abs(pal[idx] - a).mean())
    arr = np.stack(out)
    np.save(sys.argv[2], arr)
    print(arr.shape, "mean recon err", np.mean(err))
