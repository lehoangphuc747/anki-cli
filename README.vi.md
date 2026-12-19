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
