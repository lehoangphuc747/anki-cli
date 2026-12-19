# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[Anki](https://apps.ankiweb.net)용 명령줄 도구, **made by [ankivn.com](https://ankivn.com)**.
파이썬 파일 하나, 별도 의존성 없음.

## 요구 사항
- Python 3.8 이상
- **Your Anki Connector** 애드온(AnkiWeb 코드 `345934930`)이 설치된 Anki가 실행 중이어야 합니다. Anki CLI는 `127.0.0.1`의 8484 포트(다음으로 8766)로 애드온과 통신합니다.

## 설치
설치(`anki` 명령이 생깁니다):

```bash
pipx install git+https://github.com/lehoangphuc747/anki-cli
anki status
```

설치 없이 파일 하나로 실행할 수도 있습니다: `python3 anki_cli.py status`.

스크립트와 AI 에이전트는 모든 명령에 `--json`을 붙입니다. 종료 코드: 0 성공, 1 Anki 오류, 2 사용법 오류, 3 Anki에 연결 불가. 탭 완성: `eval "$(anki completion bash)"` (zsh, fish도 가능).

Windows, macOS, Linux 모두 지원합니다(Python 3.8+). Windows에서 pipx가 없으면 `py -m pip install git+https://github.com/lehoangphuc747/anki-cli`.

## AI 에이전트에게 설치 맡기기

아래 프롬프트를 Claude Code, Codex, Cursor, Gemini CLI 등 AI 에이전트에 복사하면 Anki CLI를 대신 설치해 줍니다:

```text
Install Anki CLI (made by ankivn.com) on this computer and check that it works.
Repo: https://github.com/lehoangphuc747/anki-cli

1. Check Python 3.8+ (python3 --version; on Windows: py --version).
2. Install: pipx install git+https://github.com/lehoangphuc747/anki-cli
   No pipx? Use: python3 -m pip install --user git+https://github.com/lehoangphuc747/anki-cli
   (Windows: py -m pip install git+https://github.com/lehoangphuc747/anki-cli)
3. Run: anki --version
   If "anki" is not found, add the pipx/pip bin folder to PATH, or use: python3 -m anki_cli
4. Anki must be open with the "Your Anki Connector" add-on (AnkiWeb code 345934930).
   If `anki status` says it cannot reach Anki, tell me to install the add-on and restart Anki. Do not install anything else.
5. Run: anki status   and show me the result.
6. Then add the skill: npx skills add lehoangphuc747/anki-cli
From now on use `anki --json <command>` for scripts; `anki --help` lists every command.
Never write to my collection (import-reviews --write, call with a write action) without asking me first.
```

## AI 에이전트용 스킬

스킬(SKILL.md)로 에이전트에게 명령과 안전 규칙을 알려줍니다:

```bash
npx skills add lehoangphuc747/anki-cli
```

클릭이 편하다면 `anki ui`. 브라우저에 작은 페이지가 열려 상태, 프로필(Switch), 기한 덱, Anki 자체 대화상자 버튼을 쓸 수 있습니다. 127.0.0.1에서만 열리고 주소에 비밀 토큰이 붙습니다.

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
| `dialogs` | Anki 자체의 열린 대화 상자를 번호 붙은 컨트롤과 함께 나열 (AI 에이전트용) |
| `click` / `check` / `uncheck` / `select` / `set` 컨트롤 [값] | 번호 또는 글자로 컨트롤을 누르거나 설정 (`--dialog ID`로 대화 상자 지정) |
| `close-dialog` | 맨 앞 대화 상자 닫기 |
| `shot [FILE] [--dialog main]` | 대화 상자 PNG 스크린샷 저장 |

`import-reviews` 파일 형식: `[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]` (ease 1-4, time은 Unix 밀리초).

`dialogs`로 AI 에이전트가 Anki의 팝업("Update Add-ons", "Only one copy of Anki can sync…")에 응답할 수 있습니다. `anki dialogs`를 실행한 뒤 예: `anki uncheck "Elemental"`, `anki click OK`. 비밀번호는 읽지 않습니다.

## 안전
쓰기 명령은 열려 있는 프로필을 변경합니다. 먼저 백업하고 시험 실행을 하며, 필요하면 Anki의 편집 › 실행 취소를 사용하세요. `ANKIVN_URL`로 주소를 고정할 수 있습니다.

## 라이선스
MIT. Made by ankivn.com.
