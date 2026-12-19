# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Công cụ dòng lệnh cho [Anki](https://apps.ankiweb.net), **made by [ankivn.com](https://ankivn.com)**.
Một file Python, không cần cài thư viện.

## Yêu cầu
- Python 3.8 trở lên
- Anki đang chạy với add-on **Your Anki Connector** (mã AnkiWeb `345934930`). Anki CLI nói chuyện với add-on qua `127.0.0.1` cổng 8484, rồi 8766.

## Cài đặt
Cài (có lệnh `anki`):

```bash
pipx install git+https://github.com/lehoangphuc747/anki-cli
anki status
```

Hoặc chạy thẳng một file, không cần cài: `python3 anki_cli.py status`.

Script và AI agent: thêm `--json` vào mọi lệnh. Mã thoát: 0 ok, 1 lỗi từ Anki, 2 dùng sai, 3 không nối được Anki. Gợi ý Tab: `eval "$(anki completion bash)"` (cả zsh, fish).

Chạy được trên Windows, macOS và Linux (Python 3.8+). Windows chưa có pipx thì dùng `py -m pip install git+https://github.com/lehoangphuc747/anki-cli`.

## Nhờ AI agent cài giúp

Chép prompt này cho Claude Code, Codex, Cursor, Gemini CLI hoặc AI agent bất kỳ, nó sẽ cài Anki CLI giúp bạn:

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

## Skill cho AI agent

Skill (SKILL.md) để agent biết các lệnh và luật an toàn:

```bash
npx skills add lehoangphuc747/anki-cli
```

Thích bấm chuột? `anki ui` mở một trang nhỏ trong trình duyệt: trạng thái, profile (nút Switch), deck đến hạn và nút bấm cho các hộp thoại của Anki. Chỉ nghe ở 127.0.0.1, địa chỉ có mã bí mật.

## Lệnh
| Lệnh | Việc làm |
|---|---|
| `status` | profile, số thẻ, thẻ đến hạn, đã sync chưa |
| `decks [--due] [--depth N]` | cây deck với số thẻ mới / đang học / ôn |
| `profiles` | danh sách profile (`*` là profile đang mở) |
| `switch TÊN` | đổi profile (không sync) |
| `rename-profile CŨ MỚI` | đổi tên profile (không sync) |
| `actions [từ khoá]` | liệt kê action của add-on (✎ là action ghi) |
| `call ACTION [json]` | gọi action bất kỳ của add-on |
| `import-reviews FILE [--write]` | ghi lượt ôn làm ở nơi khác từ file JSON; mặc định chỉ chạy thử, thêm `--write` để ghi thật |
| `dialogs` | liệt kê hộp thoại của chính Anki đang mở, có đánh số điều khiển (cho AI agent) |
| `click` / `check` / `uncheck` / `select` / `set` ĐIỀU_KHIỂN [GIÁ_TRỊ] | bấm hoặc đặt một điều khiển theo số hoặc chữ (`--dialog ID` để chọn hộp) |
| `close-dialog` | đóng hộp thoại đang ở trước |
| `shot [FILE] [--dialog main]` | lưu ảnh PNG của hộp thoại |

File cho `import-reviews`: `[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]` (ease 1-4, time là unix mili giây).

`dialogs` cho AI agent trả lời các popup của Anki ("Update Add-ons", "Only one copy of Anki can sync…"): chạy `anki dialogs`, rồi ví dụ `anki uncheck "Elemental"` và `anki click OK`. Mật khẩu không bao giờ bị đọc.

## An toàn
Lệnh ghi sẽ thay đổi profile đang mở. Hãy sao lưu trước, chạy thử (dry run) trước, và dùng Edit › Undo của Anki khi cần. Đặt `ANKIVN_URL` để ép dùng một địa chỉ.

## Giấy phép
MIT. Made by ankivn.com.
