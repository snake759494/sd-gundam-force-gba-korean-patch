# 직접 빌드하기

## 준비물
- 원본 롬 (README의 해시와 일치): `SD Gundam Force (Japan) (En).gba` → `work/jp.gba` 로 복사
- Python 3.12 이상, `pip install pillow numpy capstone keystone-engine`
- 글꼴: `docs/FONT_CREDITS.md` 참고

## 순서
1. `tools/build.py` 는 `work/` 에, 나머지 `tools/*.py` 는 `work/tools/` 에, `tools/emu/*` 는 `work/emu/` 에 복사합니다.
2. 빌드: `work` 폴더에서 `python -X utf8 build.py jp.gba kr.gba`
3. xdelta: `xdelta3 -e -0 -S none -s 원본.gba kr.gba 패치.xdelta`

## 검수 도구
- `emu/emu.py` — mGBA libretro 코어(ctypes)를 창 없이 구동 (코어 DLL은 따로 준비)
- `emu/nav.py` 키 입력 순서·스크린샷, `emu/allst.py` 전 스테이지 플레이, `emu/bot.py` 자동 진행(치트 포함), `emu/force.py`·`emu/msg.py`·`emu/special.py` 드문 화면 강제 표시
- 검수 도구는 미리 만들어 둔 상태저장 파일(`shots/ksel.state` 등)을 불러옵니다. `nav.py`로 만들 수 있습니다.
