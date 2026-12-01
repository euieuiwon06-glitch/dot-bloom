"""05 ORBIT — FLUX와 같은 등고선 띠 스타일, 다른 형태.
가장자리를 도는 방울 고리 → 소용돌이치며 가운데로 모여 합쳐짐 → 꽃잎 5장 달린 둥근 덩어리가 돌며 부풀고,
속에 고리 구멍이 열리고 바깥 궤도로 작은 방울이 다시 튕겨 나감. 색은 palette.py의 ORBIT(연분홍·파랑).
usage: python gen_orbit.py OUT_NPY      출력: (129, 596, 447) uint8 형상값"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from gen_flux import FRAMES, W, H, xx, yy, smooth, wyvill, bands, sample, noise_volume

NW1, NW2, NW3 = noise_volume(10, 10, 21), noise_volume(5, 6, 22), noise_volume(10, 10, 23)
CX, CY = W / 2, H / 2 + 6
rng = np.random.default_rng(31)
N_ORB = 9
ORB_R = rng.uniform(52, 70, N_ORB)          # 궤도 방울 커널 반지름
ORB_J = rng.uniform(-0.25, 0.25, N_ORB)     # 각도 흔들림
LATE = [(rng.uniform(0, 2 * np.pi), rng.uniform(175, 215), rng.uniform(26, 36), rng.uniform(0, 1)) for _ in range(8)]

def frame(k):
    t = k / (FRAMES - 1)
    e = smooth(t)
    w1, w2, w3 = sample(NW1, k, 10), sample(NW2, k, 5), sample(NW3, k, 10)
    X = xx + 12 * w1 + 4 * w2
    Y = yy + 12 * w3 + 4 * sample(NW2, (k + 30) % FRAMES, 5)
    rot = 1.35 * np.pi * e                                    # 전체가 천천히 돈다
    P = np.zeros((H, W), np.float32)

    # 1) 궤도 방울: 바깥 원에서 소용돌이치며 가운데로 (가까워질수록 커짐)
    gin = smooth((t - 0.05) / 0.6)
    for i in range(N_ORB):
        a = 2 * np.pi * i / N_ORB + ORB_J[i] + rot * (1 + 0.6 * gin)
        rad = 200 * (1 - gin) + 45 * gin
        x, y = CX + rad * np.cos(a), CY + rad * np.sin(a) * 1.25
        R = ORB_R[i] * (0.75 + 0.6 * gin)
        P += wyvill((X - x) ** 2 + (Y - y) ** 2, R) * (1 - 0.6 * smooth((t - 0.6) / 0.3))

    # 2) 꽃잎 덩어리: 가운데서 부풀며 돈다
    g = smooth((t - 0.32) / 0.5)
    if g > 0:
        P += wyvill((X - CX) ** 2 + (Y - CY) ** 2, 160 * g) * 1.1
        for j in range(5):
            a = 2 * np.pi * j / 5 - rot * 0.7 + 0.3
            x, y = CX + 125 * g * np.cos(a), CY + 150 * g * np.sin(a)
            P += wyvill((X - x) ** 2 + (Y - y) ** 2, 105 * g) * 1.0

    # 3) 늦게 튕겨 나가는 작은 방울들 (바깥 궤도를 돈다)
    for a0, rad, R, ph in LATE:
        s = smooth((t - 0.66 - 0.18 * ph) / 0.16)
        if s <= 0: continue
        a = a0 + rot * 1.4
        x, y = CX + rad * np.cos(a), CY + rad * 1.3 * np.sin(a)
        P += wyvill((xx - x) ** 2 + (yy - y) ** 2, R * (0.5 + 0.5 * s)) * s

    inside = P > 0.5
    # 4) 속 구멍: 덩어리와 함께 도는 고리 3개 + 가운데 하나
    h = smooth((t - 0.62) / 0.25)
    if h > 0:
        holes = [(CX, CY, 22 * h)]
        for j in range(3):
            a = 2 * np.pi * j / 3 - rot * 0.7 + 1.0
            holes.append((CX + 72 * np.cos(a), CY + 88 * np.sin(a), (14 + 3 * j) * h))
        for x, y, r in holes:
            inside &= ((X - x) ** 2 + (Y - y) ** 2) > r * r
    return bands(inside, w1, w2, w3)

if __name__ == "__main__":
    out = np.stack([frame(k) for k in range(FRAMES)])
    np.save(sys.argv[1], out)
    print("orbit", out.shape)
