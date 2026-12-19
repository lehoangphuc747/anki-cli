# Anki CLI

[English](README.md) · [Tiếng Việt](README.vi.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[Anki](https://apps.ankiweb.net) 的命令行工具，**made by [ankivn.com](https://ankivn.com)**。
单个 Python 文件，无需安装依赖。

## 环境要求
- Python 3.8 或更高版本
- 正在运行的 Anki，并安装 **Your Anki Connector** 插件（AnkiWeb 代码 `345934930`）。Anki CLI 通过 `127.0.0.1` 的 8484 端口（其次 8766）与插件通信。

## 安装
安装（得到 `anki` 命令）：

```bash
pipx install git+https://github.com/lehoangphuc747/anki-cli
anki status
```

或不安装直接运行单文件：`python3 anki_cli.py status`。

脚本和 AI 代理：任何命令加 `--json`。退出码：0 成功，1 Anki 报错，2 用法错误，3 连不上 Anki。Tab 补全：`eval "$(anki completion bash)"`（也支持 zsh、fish）。

支持 Windows、macOS 和 Linux（Python 3.8+）。Windows 没有 pipx 时用 `py -m pip install git+https://github.com/lehoangphuc747/anki-cli`。

## 命令
| 命令 | 功能 |
|---|---|
| `status` | 配置文件、卡片数、今日到期、是否未同步 |
| `decks [--due] [--depth N]` | 牌组树及新卡 / 学习中 / 复习数量 |
| `profiles` | 列出配置文件（`*` 表示当前打开） |
| `switch 名称` | 切换配置文件（不同步） |
| `rename-profile 旧名 新名` | 重命名配置文件（不同步） |
| `actions [关键字]` | 列出插件操作（✎ 表示会写入） |
| `call ACTION [json]` | 调用任意插件操作 |
| `import-reviews 文件 [--write]` | 从 JSON 文件记录在别处完成的复习；默认仅试运行，加 `--write` 才真正写入 |
| `dialogs` | 列出 Anki 自身已打开的对话框及编号控件（供 AI 代理使用） |
| `click` / `check` / `uncheck` / `select` / `set` 控件 [值] | 按编号或文字点击或设置控件（`--dialog ID` 指定对话框） |
| `close-dialog` | 关闭最前面的对话框 |
| `shot [文件] [--dialog main]` | 保存对话框的 PNG 截图 |

`import-reviews` 文件格式：`[{"cardId": 1, "ease": 3, "time": 1797400000000, "durationMs": 4000}]`（ease 为 1-4，time 为 Unix 毫秒）。

`dialogs` 让 AI 代理可以回应 Anki 的弹窗（"Update Add-ons"、"Only one copy of Anki can sync…"）：先运行 `anki dialogs`，再如 `anki uncheck "Elemental"` 和 `anki click OK`。不会读取密码。

## 安全
写入类命令会修改当前打开的配置文件。请先备份、先试运行，必要时使用 Anki 的 编辑 › 撤销。设置 `ANKIVN_URL` 可强制使用某个地址。

## 许可证
MIT。Made by ankivn.com。
