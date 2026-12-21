# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Command line for [Anki](https://apps.ankiweb.net), **made by [ankivn.com](https://ankivn.com)**.
One Python file, no dependencies.

## Requirements
- Python 3.8+
- Anki running with the **Your Anki Connector** add-on (AnkiWeb code `345934930`). Anki CLI talks to it on `127.0.0.1` port 8484, then 8766.

## Install
Install (gives you the `anki` command):

```bash
pipx install git+https://github.com/lehoangphuc747/anki-cli
anki status
```

Or run the single file without installing: `python3 anki_cli.py status`.

Scripts and AI agents: add `--json` to any command. Exit codes: 0 ok, 1 Anki error, 2 usage, 3 Anki unreachable. Tab completion: `eval "$(anki completion bash)"` (also zsh, fish).

Windows, macOS and Linux all work (Python 3.8+). On Windows use `py -m pip install git+https://github.com/lehoangphuc747/anki-cli` if you have no pipx.

## Install with an AI agent

Copy this prompt into Claude Code, Codex, Cursor, Gemini CLI or any AI agent and it installs Anki CLI for you:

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

## Skill for AI agents

Skill (SKILL.md) so the agent knows the commands and the safety rules:

```bash
npx skills add lehoangphuc747/anki-cli
```

Prefer clicking? `anki ui` opens a small page in your browser: status, profiles (Switch), decks due, and live buttons for Anki's own dialogs. It only listens on 127.0.0.1 with a secret address.

Prefer clicking? `anki ui` opens a small page in your browser: status, profiles (Switch), decks due, and live buttons for Anki's own dialogs. It only listens on 127.0.0.1 with a secret address.

## Commands
| Command | What it does |
|---|---|
| `status` | profile, card count, due now, unsynced? |
| `decks [--due] [--depth N]` | deck tree with new / learning / review counts |
| `profiles` | list profiles (`*` = open) |
| `switch NAME` | switch profile (no sync) |
| `rename-profile OLD NEW` | rename a profile (no sync) |
| `actions [filter]` | list add-on actions (✎ = writes) |
| `call ACTION [json]` | call any add-on action |
| `import-reviews FILE [--write]` | record reviews done elsewhere from a JSON file; dry run unless `--write` |
| `dialogs` | list Anki's own open dialogs with numbered controls (for AI agents) |
| `click` / `check` / `uncheck` / `select` / `set` CONTROL [VALUE] | press or set a control by number or text (`--dialog ID` to pick one) |
| `close-dialog` | close the dialog in front |
| `shot [FILE] [--dialog main]` | save a PNG of a dialog |
| `update` | check GitHub for a newer release |

`import-reviews` file: `[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]` (ease 1-4, time in unix ms).

`dialogs` lets an AI agent answer Anki's pop-ups ("Update Add-ons", "Only one copy of Anki can sync…"): run `anki dialogs`, then e.g. `anki uncheck "Elemental"` and `anki click OK`. Passwords are never read.

## Updates
After a command, in a terminal, the CLI prints one line on stderr if a newer GitHub release exists. It asks GitHub at most once a day and sends no data about you. Turn it off with `ANKI_NO_UPDATE_CHECK=1` (also off with `-q`, `--json`, or when stderr is not a terminal). `anki update` checks on demand.

## Safety
Writing commands change your open profile. Back up first, run the dry run, and use Anki's Edit › Undo if needed. Set `ANKIVN_URL` to force one address.

## License
MIT. Made by ankivn.com.
