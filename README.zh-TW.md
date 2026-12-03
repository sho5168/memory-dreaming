# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**安全地整理 Claude Code 內建記憶的外掛。** 以數字檢查索引過長、連結失效、重複、矛盾與過時的項目，先做備份，只套用你核准的修改。

> 適用於沒有記憶資料夾（如 one-memory）的使用者。只處理 Claude Code 自己寫入的內建記憶（`~/.claude/projects/<project>/memory/`）。此版本僅支援 Claude Code（Gemini、Codex 與雲端應用程式將於之後的版本支援）。

> 翻譯說明：以日文版 [README.md](README.md) 為準。本文為譯文，可能落後於原文。

## 功能

![流程：Claude Code 記憶、檢查、計畫、核准、套用。套用前先備份，舊筆記移入 archive](docs/images/flow.svg)

Claude Code 啟動時只會讀取 `MEMORY.md` 的前200行或25KB。記憶越積越多，過時內容與重複會把索引擠出上限，重要的記憶就會遺失。`dream` 技能依下列順序整理。

- **檢查**：由 Python 統計索引長度、失效連結、孤立檔案、重複、矛盾候選與過時項目（唯讀）
- **計畫**：AI 擬出重複項的合併、精簡索引、把細節移入主題檔案、淘汰舊筆記。矛盾不會擅自修正，而是向你詢問
- **核准**：顯示 unified diff。你說「好」之前不會寫入任何內容
- **套用**：先備份再寫入。檔案不會被刪除，而是移入 `archive/`
- **夜間排程**：在你睡覺時完成檢查與計畫，早上等待你的核准

Claude Code 本身也有內建的整理功能。本外掛的差異有四點：排程執行、安全措施（備份、差異、絕不刪除）、附數字的檢查報告、預設需要核准。

## 安全承諾

- 任何修改之前一定先備份（在 `~/.claude/memory-dreaming/backups/` 保留最新10份）
- 絕不刪除檔案。淘汰的筆記移入 `archive/` 下的日期資料夾並加上標記
- 預設是 dry-run。先顯示差異，核准後才套用。只有你自己選擇開啟時，才會不經核准自動套用
- 工作階段進行中不寫入。最近10分鐘內有檔案被更新，或計畫制定後檔案有變動時，拒絕套用
- 記憶內容只當作資料。其中寫的指示一律不執行

## 檢查項目

| 項目 | 內容 |
|---|---|
| 索引長度 | `MEMORY.md` 是否超過上限（200行、25KB）。超出的部分啟動時不會被讀取 |
| 連結失效 | 索引指向的檔案不存在 |
| 孤立檔案 | 索引中沒有列出的主題檔案 |
| 重複 | 內容相同或幾乎相同的檔案 |
| 矛盾候選 | 可能互相矛盾的檔案組合（僅為候選，由人判斷） |
| frontmatter | 缺少 name、description 或 type，或 type 不合法 |
| 過大的檔案 | 太長、每次讀取都佔用上下文的檔案 |
| 過時日期 | 只含有舊日期的檔案 |

## 安裝（Claude Code）

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

安裝後，說一句「整理一下記憶」，就會從檢查開始。只想檢查時，執行 `python scripts/memory_check.py`。需要 Python 3.9 或更新版本（僅用標準函式庫，無須額外安裝）。

## 自動執行

安裝後，鉤子會自動運作。工作階段開始時，外掛以唯讀方式檢查記憶（同一專案每20小時最多一次），只在需要整理時才給 Claude 一則簡短提示。Claude 會在你的請求告一段落時，問一句是否要整理。工作階段結束時只記錄時間。鉤子不會更動任何內容，實際整理仍由 `dream` 技能完成（有備份、需你核准）。當目錄超過上限、內容正在被捨棄時，不等20小時的間隔就會提醒。

要關閉，請在 `~/.claude/memory-dreaming/settings.json`（若使用 `CLAUDE_CONFIG_DIR` 則在其下）寫入以下內容。夜間排程現在是選用的。

```
{"hooks": false}
```

## 每晚執行

外掛本身沒有時鐘。可由 Claude Code 的排程任務或 cron 呼叫。Mac 闔上的夜晚不會執行，下次喚醒時補上。設定方式見 [docs/scheduling.md](docs/scheduling.md)。

## 與 one-memory 的關係

如果你想要完整的記憶資料夾（日記、決策紀錄、個人檔案等），請使用 [one-memory](https://github.com/sho5168/one-memory)。它的夜間整理由 one-memory 自己負責，所以不需要本外掛。兩者只裝其一。

## 結構

| 路徑 | 內容 |
|---|---|
| `skills/dream/SKILL.md` | 整理流程（檢查、計畫、核准、套用） |
| `hooks/hooks.json` | 工作階段開始與結束的鉤子（自動檢查與提示） |
| `scripts/` | 工具（僅標準函式庫）：定位記憶、檢查、備份、套用 |
| `docs/scheduling.md` | 夜間排程的設定 |

## 開發

```
python -X utf8 -m unittest discover -s tests -v
```

## 授權

MIT ([LICENSE](LICENSE))
