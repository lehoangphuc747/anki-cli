# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[Anki](https://apps.ankiweb.net) 用のコマンドラインツールです。**made by [ankivn.com](https://ankivn.com)**。
Python ファイル 1 つだけで、依存ライブラリは不要です。

## 必要なもの
- Python 3.8 以上
- **Your Anki Connector** アドオン（AnkiWeb コード `345934930`）を入れた Anki を起動しておくこと。Anki CLI は `127.0.0.1` のポート 8484（次に 8766）でアドオンと通信します。

## インストール
インストール（`anki` コマンドが使えます）:

```bash
pipx install git+https://github.com/lehoangphuc747/anki-cli
anki status
```

インストールせず単一ファイルでも実行できます: `python3 anki_cli.py status`。

スクリプトや AI エージェントは任意のコマンドに `--json` を付けます。終了コード: 0 成功、1 Anki エラー、2 使い方の誤り、3 Anki に接続できない。タブ補完: `eval "$(anki completion bash)"`（zsh、fish も可）。

Windows・macOS・Linux で動作します（Python 3.8+）。Windows で pipx がなければ `py -m pip install git+https://github.com/lehoangphuc747/anki-cli`。

## コマンド
| コマンド | 内容 |
|---|---|
| `status` | プロファイル、カード数、今日の期限、未同期かどうか |
| `decks [--due] [--depth N]` | デッキツリーと 新規 / 学習中 / 復習 の枚数 |
| `profiles` | プロファイル一覧（`*` は開いているもの） |
| `switch 名前` | プロファイル切り替え（同期なし） |
| `rename-profile 旧 新` | プロファイル名の変更（同期なし） |
| `actions [キーワード]` | アドオンのアクション一覧（✎ は書き込み） |
| `call ACTION [json]` | 任意のアクションを呼び出す |
| `import-reviews FILE [--write]` | 別の場所で行った復習を JSON から記録。既定はドライランで、`--write` を付けると実際に書き込む |
| `dialogs` | Anki 自身の開いているダイアログを番号付きコントロールで一覧表示（AI エージェント向け） |
| `click` / `check` / `uncheck` / `select` / `set` コントロール [値] | 番号または文字でコントロールを操作（`--dialog ID` でダイアログを指定） |
| `close-dialog` | 最前面のダイアログを閉じる |
| `shot [FILE] [--dialog main]` | ダイアログの PNG スクリーンショットを保存 |

`import-reviews` のファイル形式: `[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]`（ease は 1〜4、time は Unix ミリ秒）。

`dialogs` で AI エージェントが Anki のポップアップ（"Update Add-ons"、"Only one copy of Anki can sync…"）に応答できます。`anki dialogs` を実行し、例えば `anki uncheck "Elemental"` と `anki click OK` を使います。パスワードは読み取りません。

## 安全について
書き込み系コマンドは開いているプロファイルを変更します。先にバックアップを取り、ドライランを実行し、必要なら Anki の 編集 › 元に戻す を使ってください。`ANKIVN_URL` でアドレスを固定できます。

## ライセンス
MIT。Made by ankivn.com。
