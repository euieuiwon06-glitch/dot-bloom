"""코드로 만든 형상값(gen_motion.py)에 01번(원본 화면 녹화)처럼 살짝 흐림 + 노이즈를 입힌다.
usage: python soften.py IN_NPY OUT_NPY   (env: BLUR=2.8 MOTTLE=3.5 GRAIN=0.7 MSCALE=6 SEED=3)
- BLUR   : 가장자리 흐림 (가우시안 sigma, px @ 447x596)
- MOTTLE : 덩어리 속 굵은 얼룩 세기 (원본의 압축 얼룩 느낌)
- GRAIN  : 고운 입자 세기
노이즈는 프레임마다 새로 뽑되, 얼룩은 이웃 프레임과 섞어 깜빡임 없이 천천히 바뀌게 한다."""
import os, sys, numpy as np
from scipy.ndimage import gaussian_filter

BLUR = float(os.environ.get("BLUR", "2.8"))
MOTTLE = float(os.environ.get("MOTTLE", "3.5"))
GRAIN = float(os.environ.get("GRAIN", "0.7"))
SEED = int(os.environ.get("SEED", "3"))
MSCALE = float(os.environ.get("MSCALE", "6"))   # 얼룩 크기(px)

def soften(F, blur=BLUR, mottle=MOTTLE, grain=GRAIN, seed=SEED):
    rng = np.random.default_rng(seed)
    n, h, w = F.shape
    # 굵은 얼룩: 공간 sigma MSCALE, 시간축으로도 부드럽게
    m = rng.standard_normal((n, h, w)).astype(np.float32)
    m = gaussian_filter(m, (1.5, MSCALE, MSCALE))
    m /= m.std() + 1e-6
    out = np.empty_like(F)
    for k in range(n):
        f = gaussian_filter(F[k].astype(np.float32), blur)
        # 밝은(번짐·중심) 부분일수록 얼룩이 잘 보이게 — 원본도 바탕보다 덩어리 속이 얼룩짐
        wgt = 0.35 + 0.65 * np.clip(f / 200, 0, 1)
        g = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 0.6)
        g /= g.std() + 1e-6
        f = f + mottle * m[k] * wgt + grain * g
        out[k] = np.clip(f, 0, 255).round().astype(np.uint8)
    return out

if __name__ == "__main__":
    F = np.load(sys.argv[1])
    np.save(sys.argv[2], soften(F))
    print("softened", F.shape, dict(BLUR=BLUR, MOTTLE=MOTTLE, GRAIN=GRAIN))
