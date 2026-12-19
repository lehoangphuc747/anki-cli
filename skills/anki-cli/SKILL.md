---
name: anki-cli
description: Use the `anki` command line (Anki CLI, made by ankivn.com) to read the user's running Anki, switch or rename profiles, replay reviews, and see and press Anki's own dialogs (Update Add-ons, warnings). Use when an agent needs a quick shell command instead of the full Your Anki Connector API, or when a native Anki dialog blocks the add-on.
---

# Anki CLI

`anki` talks to the **Your Anki Connector** add-on (AnkiWeb code `345934930`) on `127.0.0.1` port 8484, then 8766. Anki must be open.

## Setup (once)

1. `anki --version`. If the command is missing: `pipx install git+https://github.com/lehoangphuc747/anki-cli`
   (no pipx: `python3 -m pip install --user git+https://github.com/lehoangphuc747/anki-cli`; Windows: `py -m pip install ...`).
   Still not on PATH: use `python3 -m anki_cli`.
2. `anki status`. Exit code 3 = cannot reach Anki: ask the user to open Anki and install the add-on. Install nothing else.

## Rules

- Always add `--json` when you parse the output. Exit codes: 0 ok, 1 Anki error, 2 usage, 3 Anki unreachable.
- Reading is free: `status`, `decks [--due] [--depth N]`, `profiles`, `actions [filter]`, `dialogs`.
- Ask the user before anything that writes: `switch`, `rename-profile`, `import-reviews --write`, `call <writing action>`.
  `import-reviews` is a dry run unless `--write`: always dry-run first and show the result. `anki actions` marks writing actions with ✎.
- Never test with empty or fake data on the user's real collection. Use the `test` profile or a copy.
- Switching profile takes a few seconds: poll `anki profiles --json` until `profileOpen` is true.
- For anything the CLI has no command for: `anki call <action> '<json params>'` (list them with `anki actions`).

## Native dialogs (when Anki shows a window the add-on cannot answer)

1. `anki dialogs --json` lists open dialogs with numbered controls.
2. Act by number or text: `anki click 3`, `anki click "Close"`, `anki check 2`, `anki uncheck 2`, `anki select "Item"`, `anki set 1 "value"`, `anki close-dialog`. Add `--dialog <id>` when several are open.
3. `anki dialogs` again to confirm the state changed. `anki shot out.png` saves a picture if text is not enough.
4. Password fields are never read or written. Hand those to the user. Do not tick or press anything the user did not ask for (for example a warning about full sync: stop and ask).

## Commands

| Command | Does |
|---|---|
| `status` | profile, card count, due now, unsynced |
| `decks` | deck tree with new / learning / review |
| `profiles`, `switch NAME`, `rename-profile OLD NEW` | profiles (no sync) |
| `import-reviews FILE` (or `-`) | replay reviews done elsewhere; FILE = `[{cardId, ease, time, durationMs}]` |
| `dialogs`, `click`, `check`, `uncheck`, `select`, `set`, `close-dialog`, `shot` | native dialogs |
| `actions [filter]`, `call ACTION [JSON]` | every add-on action |
| `completion bash\|zsh\|fish\|powershell` | Tab completion |
