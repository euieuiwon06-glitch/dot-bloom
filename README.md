# DOT BLOOM

형상 4종. **스페이스** = 영상처럼 재생(끝에서 다시 누르면 되돌아감, 재생 중엔 방향 전환), **Tab** = 다음 형상(Shift+Tab 이전).
모바일: 탭 = 재생, 좌우로 밀기 = 형상 전환.

| # | 이름 | 움직임 | 출처 |
|---|---|---|---|
| 01 | BLOOM | 가운데 세로 막대 → 양옆 기둥 → 큰 고리 | 바탕화면 `12-01 115903.mp4`에서 형상값 추출 |
| 02 | RIPPLE | 가운데 덩어리 → 마름모 물결 두 겹이 퍼짐 | `tools/gen_motion.py ripple` |
| 03 | CROSS | 네 모서리 덩어리가 대각선을 타고 모여 X + 가운데 꽃 | `tools/gen_motion.py cross` |
| 04 | FLUX | 흩어진 방울 → 왼쪽 덩어리가 물결치며 C 자로 번짐 → 속 구멍·떨어지는 방울 (레퍼런스 등고선 팔레트) | `tools/gen_flux.py` |

- 흐름: field.npy (extract_field.py / gen_motion.py → soften.py로 01번처럼 흐림·노이즈) → `tools/build_atlas.py FIELD assets NAME` → WebGL이 팔레트를 입혀 그림
- 팔레트: `tools/palette.py` (BRIGHT = 01~03, FLUX = 04). 모드별 팔레트·입자 노이즈는 `PALETTE=FLUX GRAIN=0.03 python tools/build_atlas.py ...`로 각 json에 들어감
- 영상 파일: `[PALETTE=.. GRAIN=..] tools/render_video.py FIELD OUT_DIR` → ffmpeg 30fps
