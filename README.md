# 🎄 Python-ChristmasTree

멘토링 시간에 배운 내용을 토대로 파이썬 개인 복습하기

글자(`.:-=+*coae0#%@`)로 그린 3D 크리스마스 트리가 빙글빙글 돌아가는 파이썬 프로그램.
트리 위에서 장식이 반짝이고, 밤하늘에서는 별이 빛나고 눈이 내려요. 배경에는 캐롤이 흘러나옴.
화면 아래에서는 트리를 만드는 코드가 한 글자씩 타이핑된다.

## 실행하기

```bash
pip install pygame-ce numpy
python Main.py
```

## 조작키

| 키 | 기능 |
|---|---|
| `F` | 전체화면 켜기/끄기 (TV 모드) |
| `M` | 음악 끄기/켜기 |
| `Space` | 멈춤 / 다시 시작 |
| `←` `→` | 회전 속도 바꾸기 |
| `R` | 처음부터 다시 |
| `Esc` | 종료 |

## 🎵 배경음악

음악 파일 없이 **징글벨 → We Wish You a Merry Christmas → 고요한 밤**을 numpy로 직접 합성해서 반복 재생.
(셋 다 저작권이 끝난 옛 캐롤.)
같은 폴더에 `carol.mp3` / `carol.ogg` / `carol.wav` 파일을 넣으면 그 음악이 대신 나옴.

## 📺 TV에 틀기

1. 노트북을 TV에 HDMI로 연결하거나 AirPlay로 **화면 미러링**을 함.
2. `python Main.py`를 실행하고 `F` 키를 누름.
3. 처음부터 전체화면으로 켜고 싶으면 `settings.py`에서 `FULLSCREEN = True`로 바꾸면 됨.

## 파일 구성

| 파일 | 하는 일 |
|---|---|
| `Main.py` | 창을 띄우고 계속 다시 그림 (이 파일을 실행) |
| `tree.py` | 트리를 3D 점(잎, 장식, 별)으로 만듦 |
| `draw.py` | 3D 점을 돌리고 빛을 비춰서 글자 칸에 그림 |
| `sky.py` | 밤하늘의 별과 내리는 눈을 그림 |
| `code_panel.py` | 화면 아래에 코드가 타이핑되는 모습을 그림 |
| `music.py` | 캐롤을 합성해서 틂 |
| `settings.py` | 화면 크기, 속도, 눈송이 수 같은 설정을 모아 둔 곳 |

## 바꿔 보기

`settings.py`의 숫자를 바꿀 수 있음.

- `NEEDLES`: 잎 개수
- `ORNAMENTS`: 장식 개수
- `SNOWFLAKES`: 눈송이 수
- `SPIN`: 회전 속도
- `LETTERS`: 그림에 쓰는 글자들

`tree.py`의 `default_rng(25)` 숫자를 바꾸면 트리 모양이 달라짐.
