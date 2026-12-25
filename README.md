# SD건담 포스 (GBA) 비공식 한글패치

게임보이 어드밴스 일본판 **SDガンダムフォース (SD건담 포스)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『SD건담 포스』는 반다이가 2004년 8월 5일에 낸 게임보이 어드밴스용 횡스크롤 액션 게임입니다(개발 톰 크리에이트). 같은 이름의 TV 애니메이션이 바탕이며, 캡틴 건담·제로·바쿠네츠마루 셋을 바꿔 가며 다섯 에피소드를 진행합니다. 일본판이지만 메뉴와 안내는 영어로 되어 있고, 이 패치는 그 글자를 모두 한국어로 바꿉니다. 대사로 진행하는 게임이 아니라서 대사 창은 원래 없습니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 롬** 을 준비합니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\SD Gundam Force (Japan) (En).gba'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 롬, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "SD Gundam Force (Japan) (En).gba" SDGundamForce_KO_v1.0.xdelta "SD Gundam Force (Korean).gba"
     ```
3. 만들어진 `.gba` 를 GBA 에뮬레이터(mGBA, VisualBoyAdvance-M 등)에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 롬 크기 | 8,388,608 바이트 |
| 원본 롬 MD5 | `39de567a848af58c088c621c89007c4e` |
| 원본 롬 SHA-1 | `7d1b467392a8417dd41c3ffd85c26d9387eb285f` |
| xdelta 크기 | 118,324 바이트 |
| xdelta SHA-256 | `8c443c79c37e54d1dcc64ccceb42bed2d7dac4aa85c17c19e83015106ffd1707` |
| 결과 롬 크기 | 8,388,608 바이트 |
| 결과 롬 MD5 | `35f3421706c483419f2ff6b794c01122` |
| 결과 롬 SHA-256 | `74ca49405b681b0cc0883d4ce0873151aaa614f27559a209f058035b4a9f2381` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 그래픽 배치가 달라 화면이 깨질 수 있습니다.
- 저장 형식은 바꾸지 않았습니다.
- xdelta는 압축하지 않은 형식입니다.

## 한글화 내용
- 메뉴·옵션·개인 기록·스페셜(에피소드 선택, 각종 어택) 화면 전체
- 에피소드 제목 5개, 지역 이름과 스테이지 표시
- 플레이 화면 글자: 점수·콤보·격파·보스·히트!·레벨업!·1업!·슈퍼 방어·HP 회복·서둘러!·전진·일시정지
- 체크 포인트·에피소드 클리어·결과표·랭크·계속·게임 오버·준비/시작·경고!·타임 업
- 「자코자코 아워」 제목 그림, 말풍선, 스태프롤 전체
- 타이틀 로고 위 작은 한글 부제 「SD건담 포스」 (로고를 가리지 않는 자막 방식)
- 글꼴: 작은 글자는 갈무리를 원래 픽셀 크기 그대로, 큰 제목 그림은 나눔스퀘어 네오

## 그대로 둔 것
- 타이틀 로고 본체, 저작권 표시, HP·LV·L·R 표시, 배경 속 간판 글자(SDG 등), 음악·음성

## 검증 범위
mGBA 코어에서 자동 조작으로 확인했습니다. **잔기 고정, 적 체력 1, 구역 건너뛰기 치트를 썼으며**, 치트 없이 처음부터 끝까지 한 번에 이어서 플레이한 것은 아닙니다.
- 스테이지 데이터 64개를 모두 불러와 세 캐릭터로 각각 한 번씩, 모두 세 차례 플레이
- 다섯 에피소드의 보스 격파 → 결과 화면 → 다음 에피소드, 최종 보스 → 엔딩 → 스태프롤 → 타이틀 복귀를 세 차례 확인
- 옵션·기록·스페셜 메뉴 전체와 게임 오버·계속·초기화 화면
- 타임 업, 에피소드 클리어 표시는 강제로 띄워 확인했고, 말풍선은 그래픽 데이터로만 확인했습니다.
- 실기와 플래시 카트리지에서는 확인하지 못했습니다. 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![플레이어 선택](docs/images/02_select.png) | ![에피소드 제목](docs/images/03_episode.png) |
| ![플레이](docs/images/04_stage.png) | ![1업](docs/images/05_oneup.png) |
| ![체크 포인트](docs/images/06_checkpoint.png) | ![보스전 경고](docs/images/07_boss.png) |
| ![자코자코 아워](docs/images/08_zakohour.png) | ![결과](docs/images/09_result.png) |
| ![개인 기록](docs/images/10_record.png) | ![스페셜](docs/images/11_special.png) |
| ![스태프롤](docs/images/12_ending.png) | |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
