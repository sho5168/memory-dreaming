# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**一款在夜間整理 one-memory 記憶資料夾的外掛。** 它會補回漏寫的日記，把學到的內容移入記憶資料夾，檢查重複、過大與矛盾之處，並重建目錄與索引（夜間整理＝dreaming）。

> 從 [one-memory](https://github.com/sho5168/one-memory) 中單獨拆出 `dreaming` 技能，讓它可以獨立安裝。它不含對話中的記憶讀寫、首次設定與 hook，是只專注於**夜間整理**的元件。（說明書本身是以日語撰寫。）

> 翻譯說明：日語版 [README.md](README.md) 是正本。本文是它的翻譯，更新可能稍有落後。

## 它做什麼

![夜間整理的流程：補回日記、移動學到的內容、清理、寫確認備忘、重建目錄與 boot.md、回報](docs/images/nightly-pass.svg)

代理依照 `skills/dreaming/SKILL.md` 的步驟，執行以下動作：

1. **補回**：從本機對話記錄中找出日記「日誌」欄缺少的對話並補上（`scripts/diary_backfill.py`；僅限 Claude Code；不保存對話全文）
2. **移動所學**：把日記日誌中的內容移到 `profile/` 等資料夾（私人事項不移動）
3. **清理**：合併重複、拆分過大的檔案、標出矛盾、把舊的決定日誌行依月份歸檔、合併同步衝突副本、合併各裝置的帳冊（`vault_check.py`、`decisions_rollover.py`、`conflict_merge.py`、`ledger_fold.py`）。不刪除檔案，也不丟棄既有的行；矛盾只寫入確認備忘，不擅自修改
4. **重建**目錄、`.agent/boot.md` 與 `.agent/build/`（`memory_boot.py`、`memory_compile.py`）

## 前提條件

- **由 one-memory 建立的記憶資料夾**（結構相同：`settings.md`、`decisions.md`、`diary/`、`review-notes.md` 等）。本外掛不會建立記憶資料夾；請用 one-memory 的「開始設定」來建立
- Python 3.9 以上（僅用標準函式庫，不需額外安裝）
- 記憶資料夾的位置與 one-memory 相同方式讀取：`~/.work-agent/config.json` 中的 `vault`（也可用環境變數 `WORK_AGENT_VAULT`）

## 安裝（Claude Code）

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

安裝後，請說「`dreaming の手順で夜間の整理をして`」，即可當場執行一次。也附有 Codex、Cursor、Antigravity 的清單檔（`.codex-plugin/`、`.cursor-plugin/`、`.antigravity-plugin/`、`.agents/plugins/`），但主要以 Claude Code 驗證過。

## 每晚執行

外掛本身沒有時鐘。請在桌面應用程式的排程任務中，把請求文字「`dreaming の手順で夜間の整理をして`」登記為每天 3:00（預設）執行。**夜間排程只在一台電腦上設定**（多台電腦同時整理會產生同步衝突）。建立方式、權限與確認方法請見 [docs/scheduling.md](docs/scheduling.md)（日語）。

## 與 one-memory 的關係（巢狀）

**one-memory 內建了本外掛的 `dreaming` 技能與腳本**（one-memory ＝ memory-dreaming ＋ 其他部分）。使用 one-memory 的人不需要安裝本外掛；只想要夜間整理的人，可以單獨安裝本外掛。**兩者只裝其一**（兩個都裝，會出現兩個同名的 `dreaming` 技能，此時請移除 memory-dreaming）。夜間排程也不要重複建立。 再往外一層，**personal-work-agent 內建了 one-memory**（personal-work-agent ⊃ one-memory ⊃ memory-dreaming，三層巢狀）。三者只裝其一。

![巢狀關係：personal-work-agent 包含 one-memory，one-memory 又包含 memory-dreaming（dreaming 技能與共用腳本）。正本在內層儲存庫，透過 sync_dreaming.py 與 sync_one_memory.py 向外同步。三者只裝其一](docs/images/nested.svg)

**本儲存庫是正本。** dreaming 的說明書與這裡的腳本都在這裡修改。要同步到 one-memory，請在 one-memory 的檢出目錄執行 `python tools/sync_dreaming.py --from <本儲存庫的路徑>`（不要直接在 one-memory 裡修改）。 外層外掛想增加的功能，不放進本儲存庫的共用腳本，而是透過固定的少量擴充點（`scripts/memory_extension.py`，約定見 [docs/extension.md](docs/extension.md)）新增。

## 結構

| 路徑 | 內容 |
|---|---|
| `skills/dreaming/SKILL.md` | 夜間整理的說明書 |
| `skills/dreaming/references/` | 讀寫規範（`memory-conventions`）與目錄格式（`memory-index`）。內容與 one-memory 的說明書相同 |
| `scripts/` | 說明書呼叫的工具（僅標準函式庫）。正本在這裡（會內建到 one-memory） |
| `templates/`・`examples/sample-vault/` | 測試使用的最小範本與範例（虛構的記憶資料夾） |
| `docs/scheduling.md` | 排程執行的設定 |

## 開發

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/` 與 `scripts/` 的正本在本儲存庫。先在這裡修改，再到 one-memory 執行 `tools/sync_dreaming.py` 更新內建部分。

## 授權

MIT ([LICENSE](LICENSE))
