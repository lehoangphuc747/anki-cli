# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[Anki](https://apps.ankiweb.net)용 명령줄 도구, **made by [ankivn.com](https://ankivn.com)**.
파이썬 파일 하나, 별도 의존성 없음.

## 요구 사항
- Python 3.8 이상
- **Your Anki Connector** 애드온(AnkiWeb 코드 `345934930`)이 설치된 Anki가 실행 중이어야 합니다. Anki CLI는 `127.0.0.1`의 8484 포트(다음으로 8766)로 애드온과 통신합니다.

## 설치
[최신 릴리스](../../releases/latest)에서 `anki.py`를 받아 실행합니다.
```bash
python3 anki.py status
```
선택: `alias anki='python3 /경로/anki.py'`

## 명령
| 명령 | 기능 |
|---|---|
| `status` | 프로필, 카드 수, 오늘 만기, 미동기화 여부 |
| `decks [--due] [--depth N]` | 덱 트리와 새 카드 / 학습 중 / 복습 수 |
| `profiles` | 프로필 목록 (`*`는 열려 있는 프로필) |
| `switch 이름` | 프로필 전환 (동기화 없음) |
| `rename-profile 이전 새이름` | 프로필 이름 변경 (동기화 없음) |
| `actions [키워드]` | 애드온 액션 목록 (✎는 쓰기 동작) |
| `call ACTION [json]` | 임의의 애드온 액션 호출 |
| `import-reviews FILE [--write]` | 다른 곳에서 한 복습을 JSON 파일에서 기록. 기본은 시험 실행이며 `--write`를 붙여야 실제로 기록 |

`import-reviews` 파일 형식: `[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]` (ease 1-4, time은 Unix 밀리초).

## 안전
쓰기 명령은 열려 있는 프로필을 변경합니다. 먼저 백업하고 시험 실행을 하며, 필요하면 Anki의 편집 › 실행 취소를 사용하세요. `ANKIVN_URL`로 주소를 고정할 수 있습니다.

## 라이선스
MIT. Made by ankivn.com.
