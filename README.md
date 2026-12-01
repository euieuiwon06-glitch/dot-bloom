# DOT BLOOM

점 격자 형상이 스페이스바(모바일은 탭)를 누르면 피어나는 웹. 끝에서 다시 누르면 되돌아감.

- 원본: 바탕화면 `12-01 115903.mp4` (4.3초, 129프레임) → 색을 거꾸로 읽어 형상값 추출 → 화사한 보색 팔레트로 WebGL 렌더
- `tools/extract_field.py` 프레임 → field.npy / `tools/build_atlas.py` → `assets/` / `tools/render_video.py` → 보색 영상 프레임
- 팔레트: `tools/palette.py` (바꾸면 build_atlas 다시 실행)
