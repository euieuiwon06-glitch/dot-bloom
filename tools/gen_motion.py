"""원본과 같은 점 격자 스타일로 새 움직임 형상값(field)을 코드로 생성.
usage: python gen_motion.py MODE OUT_NPY   (MODE: ripple | cross)
출력: (129, H, W) uint8, 원본 아틀라스와 같은 해상도(패널 596x794의 0.75배)"""
import sys, numpy as np

FRAMES, SCALE = 129, 0.75
W, H = round(596 * SCALE), round(794 * SCALE)            # 447 x 596
GX = (np.arange(12) * 45 + 51) * SCALE                   # 점 중심(원본 화면 좌표 - 패널 시작)
GY = (np.arange(16) * 45 + 58) * SCALE
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# 정규화 좌표: 패널 중심 0, 가로 -1..1, 세로는 같은 간격 비율
cx, cy = GX.mean(), GY.mean()
half = (GX[-1] - GX[0]) / 2
DU = (GX - cx) / half                       # 12개, -1..1
DV = (GY - cy) / half                       # 16개, 약 -1.36..1.36
U, V = np.meshgrid(DU, DV)                  # (16,12)
rng = np.random.default_rng(7)
JIT = rng.random((16, 12)).astype(np.float32)
JIT = (JIT + JIT[:, ::-1] + JIT[::-1, :] + JIT[::-1, ::-1]) / 4   # 상하좌우 대칭 유지

def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

# 바탕 은은한 빛 + 가장자리 어둡게
edge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy])
AMB = (10 + 34 * smooth(edge / 80)).astype(np.float32)

def bump(d, w): return np.exp(-(d / w) ** 2)

def render(v):
    """점 값 v(16x12, 0..1) -> 형상값 이미지 (0..255)"""
    P = np.zeros((H, W), np.float32); G = np.zeros((H, W), np.float32)
    for j in range(16):
        for i in range(12):
            s = float(v[j, i])
            if s < 0.01: continue
            d2 = (xx - GX[i]) ** 2 + (yy - GY[j]) ** 2
            R = 0.8 + 14.5 * s ** 1.3                           # 중심 원 반지름
            P += R * R / (d2 + 1.5)
            G += s ** 1.3 * np.exp(-d2 / (2 * (7 + 15 * s) ** 2))  # 넓은 크림색 번짐
    glow = AMB + (162 - AMB) * np.clip(G * 1.25, 0, 1) ** 0.75
    halo = 165 * np.clip(P, 0, 1) ** 2
    core = 205 + 48 * np.clip((P - 1) / 3, 0, 1)
    F = np.where(P >= 1, core, np.maximum(glow, halo))
    return np.clip(F, 0, 255).astype(np.uint8)

def base_dots(t):
    """모든 점이 가지는 작은 기본값(원본처럼 격자가 늘 보이게)"""
    w = 0.5 + 0.5 * np.sin(2 * np.pi * (JIT * 3 + t * 1.1))
    return 0.06 + 0.20 * w ** 2 * (JIT > 0.3)

def mode_ripple(t):
    """중심 덩어리가 터지며 마름모 물결 두 겹이 퍼져 나가 이중 테두리로 남음"""
    e = smooth(t)
    d = np.abs(U) + np.abs(V) * 0.78                      # 마름모 거리
    r1 = 0.10 + 1.12 * e
    r2 = 0.62 * smooth((t - 0.25) / 0.75)
    ring1 = bump(d - r1, 0.11 + 0.05 * e)
    ring2 = 0.9 * bump(d - r2, 0.10) * smooth((t - 0.25) / 0.2)
    core = bump(d, 0.36) * (1 - smooth(t / 0.35))         # 처음엔 가운데 덩어리
    v = np.maximum.reduce([ring1, ring2, core]) * (0.75 + 0.5 * JIT)
    return np.clip(np.maximum(v, base_dots(t)), 0, 1)

def mode_cross(t):
    """네 모서리 덩어리가 대각선을 타고 모여 X 자를 그리고 가운데 꽃 모양으로 피어남"""
    e = smooth(t)
    a = np.abs(U); b = np.abs(V) * 0.74
    pos = 1.0 - 0.95 * e                                  # 대각선 위 덩어리 위치(모서리 -> 중심)
    along = (a + b) / 2
    off = np.abs(a - b)
    head = bump(along - pos, 0.16) * bump(off, 0.22)
    trail = 0.7 * smooth((along - pos) / 0.25) * bump(off, 0.13) * smooth(t / 0.4)
    corner = 0.9 * bump(np.hypot(a - 1.0, b - 1.0), 0.28) * (1 - e) ** 1.2
    r = np.hypot(a, b * 1.1)
    petal = smooth((t - 0.55) / 0.45) * np.maximum(bump(r, 0.42), 0.8 * bump(np.minimum(a, b), 0.12) * bump(r - 0.55, 0.35))
    v = np.maximum.reduce([head, trail, corner, petal]) * (0.72 + 0.5 * JIT)
    return np.clip(np.maximum(v, base_dots(t)), 0, 1)

MODES = {"ripple": mode_ripple, "cross": mode_cross}

if __name__ == "__main__":
    fn = MODES[sys.argv[1]]
    out = np.stack([render(fn(k / (FRAMES - 1))) for k in range(FRAMES)])
    np.save(sys.argv[2], out)
    print(sys.argv[1], out.shape)
