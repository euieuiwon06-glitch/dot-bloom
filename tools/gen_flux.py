"""04 FLUX — 레퍼런스(흰 바탕 + 민트/주황/빨강/분홍/파랑 등고선 띠 + 연두 속)의 유기적 덩어리.
흩어진 작은 방울(고리) → 왼쪽에서 덩어리가 물결치며 위·아래 팔로 번져 C 자를 이룸
→ 속에 구멍(고리)이 열리고, 비어 있는 오른쪽 가운데에 방울이 떨어져 나가 떠다님.
방식: 메타볼로 덩어리 경계를 정한 뒤, 경계에서 떨어진 거리로 띠 색을 매긴다(안쪽 띠 또렷, 바깥 번짐 넓게).
usage: python gen_flux.py OUT_NPY      출력: (129, 596, 447) uint8 형상값 (0=흰 바탕, 255=연두 속)
고운 입자 노이즈는 웹 셰이더/영상 렌더에서 화면 해상도로 따로 입힌다."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter, zoom, distance_transform_edt

FRAMES, W, H = 129, 447, 596
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def noise_volume(scale, tsig, seed):
    """시간에 따라 천천히 흐르는 저주파 노이즈"""
    r = np.random.default_rng(seed)
    v = r.standard_normal((FRAMES, H // scale + 2, W // scale + 2)).astype(np.float32)
    v = gaussian_filter(v, (tsig, 2.0, 2.0), mode="wrap")
    return v / v.std()
NW1, NW2, NW3 = noise_volume(10, 10, 1), noise_volume(5, 6, 2), noise_volume(10, 10, 3)
def sample(vol, k, scale): return zoom(vol[k], scale, order=1)[:H, :W]

# ---- 덩어리 뼈대: (x, y, 반지름, 부풀기 시작 시점 0..1) ----
B = []
for y in np.linspace(60, 540, 12):                           # 왼쪽 기둥 (가운데부터 위아래로 번짐)
    B.append((rng.uniform(-10, 70), y, rng.uniform(55, 75), abs(y - 300) / 300 * 0.35))
for s in np.linspace(0, 1, 8):                               # 위쪽 팔: 오른쪽으로 뻗으며 살짝 처짐
    B.append((90 + 300 * s, 120 + 60 * s ** 2 + rng.normal(0, 10), rng.uniform(34, 48) * (1 - 0.35 * s), 0.30 + 0.45 * s))
for s in np.linspace(0, 1, 7):                               # 아래쪽 팔
    B.append((80 + 220 * s, 470 - 30 * s ** 2 + rng.normal(0, 10), rng.uniform(34, 46) * (1 - 0.3 * s), 0.35 + 0.45 * s))
for _ in range(6):                                           # 속 채우기
    B.append((rng.uniform(60, 170), rng.uniform(180, 420), rng.uniform(50, 70), rng.uniform(0.15, 0.4)))
B = np.array(B, np.float32)

# 흩어진 작은 방울: 처음 장면에 떠 있다가 덩어리에 먹히고, 일부는 끝에 비어 있는 오른쪽에 다시 떠오름
D = np.array([(rng.uniform(40, 420), rng.uniform(40, 560), rng.uniform(7, 14), rng.uniform(0, 1)) for _ in range(24)]
             + [(rng.uniform(260, 400), rng.uniform(260, 420), rng.uniform(5, 12), 2 + rng.uniform(0, 1)) for _ in range(7)],
             np.float32)
# 속 구멍 (x, y, 반지름, 열리는 시점)
HOLES = np.array([(120, 250, 16, 0.55), (60, 360, 12, 0.62), (190, 160, 11, 0.7), (150, 440, 13, 0.66),
                  (40, 170, 9, 0.78), (210, 470, 10, 0.82), (100, 520, 8, 0.86)], np.float32)

def wyvill(d2, r):
    q = np.clip(1 - d2 / (r * r), 0, 1)
    return q * q * q

def frame(k):
    t = k / (FRAMES - 1)
    w1, w2, w3 = sample(NW1, k, 10), sample(NW2, k, 5), sample(NW3, k, 10)
    X = xx + 14 * w1 + 4 * w2                                 # 경계가 물결치게 공간을 휨
    Y = yy + 14 * w3 + 4 * sample(NW2, (k + 30) % FRAMES, 5)
    P = np.zeros((H, W), np.float32)
    for x, y, r, st in B:
        g = smooth((t - st * 0.8) / 0.35)
        if g <= 0: continue
        P += wyvill((X - x) ** 2 + (Y - y) ** 2, r * 1.3 * (0.3 + 0.7 * g)) * (0.4 + 0.6 * g)
    for x, y, r, ph in D:
        if ph < 2:   # 처음부터 떠 있다가 흡수
            a = 1 - smooth((t - 0.1 - 0.5 * ph) / 0.2)
        else:        # 끝에 떨어져 나옴
            a = smooth((t - 0.62 - 0.25 * (ph - 2)) / 0.18)
        if a <= 0.01: continue
        P += wyvill((xx - x) ** 2 + (yy - y) ** 2, r * 2.2 * (0.5 + 0.5 * a)) * a
    inside = P > 0.5
    for x, y, r, st in HOLES:                                 # 구멍: 속을 동그랗게 비움
        g = smooth((t - st) / 0.22)
        if g <= 0: continue
        rr = r * 1.9 * (0.3 + 0.7 * g)
        inside &= ((X - x) ** 2 + (Y - y) ** 2) > rr * rr
    return bands(inside, w1, w2, w3)

def bands(inside, w1, w2, w3):
    """덩어리 안/밖 마스크 -> 경계에서 떨어진 거리로 등고선 띠 형상값 (gen_orbit.py도 사용)"""
    dout = distance_transform_edt(~inside).astype(np.float32)  # 바깥: 경계에서 떨어진 거리
    din = distance_transform_edt(inside).astype(np.float32)
    # 띠 두께가 곳곳에서 다르게 (레퍼런스처럼 어떤 곳은 번짐이 두껍고 어떤 곳은 얇음)
    spread = 1.0 + 0.55 * np.clip(w2 * 0.8 + w1 * 0.5, -1.2, 1.6)
    d = dout / (spread * 21.0)
    v_out = 0.80 * np.exp(-d ** 1.05)                          # 0.80 = 파랑(경계)
    v_in = 0.80 + 0.20 * smooth(din / (13 + 10 * np.abs(w3)))
    v = np.where(inside, v_in, v_out)
    v = gaussian_filter(v, 1.1)
    return np.clip(v * 255, 0, 255).round().astype(np.uint8)

if __name__ == "__main__":
    out = np.stack([frame(k) for k in range(FRAMES)])
    np.save(sys.argv[1], out)
    print("flux", out.shape)
