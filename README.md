# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Claude Code 自身のメモリを、安全に整えるプラグイン。** 目次の肥大・リンク切れ・重複・矛盾・古い項目を数字で点検し、控えを取ってから、承認された変更だけを適用する。

> 記憶フォルダ（one-memory など）を持たない人向け。対象は、Claude Code が自分で書く組み込みメモリ（`~/.claude/projects/<project>/memory/`）だけ。この版は Claude Code だけに対応（Gemini・Codex・クラウドのアプリは、あとの版で）。

## 何をするか

![Claude Code のメモリから、健康診断、計画、承認、適用の順に進む図。適用の前に控えを取り、古いノートは archive へ移す](docs/images/flow.svg)

Claude Code は、起動時に `MEMORY.md` の先頭200行か25KBまでしか読まない。メモリが育つと、古い記憶や重複が目次を押し出し、大事な記憶が落ちる。`dream` スキルが、次の順で整える。

- **診断**：目次の長さ・リンク切れ・孤立ファイル・重複・矛盾の候補・古い項目を、Python が数える（読み取り専用）
- **計画**：AI が、重複の統合・目次の短縮・詳細のトピックファイルへの移動・古いノートの退役を案にする。矛盾は勝手に直さず、質問する
- **承認**：差分（unified diff）を見せる。利用者が「はい」と言うまで何も書かない
- **適用**：控えを取ってから書く。ファイルは消さず、`archive/` へ移す
- **夜の定期実行**：寝ている間に診断と計画までを作り、朝に承認を待つ

Claude Code には組み込みの整理機能もある。このプラグインの違いは、定期実行・控えと差分と「消さない」安全策・数字つきの診断・既定は承認制、の4点。

## 安全の約束

- 変更の前に必ず控えを取る（`~/.claude/memory-dreaming/backups/` に新しい10件）
- ファイルは消さない。退役させるノートは `archive/` の日付フォルダへ移し、印を付ける
- 既定は dry-run。差分を見せて、承認されてから適用する。承認なしの自動適用は、利用者が自分で選んだときだけ
- セッション中は書かない。直近10分以内に更新されたファイルがあるとき、計画のあとにファイルが変わったときは、適用を断る
- メモリの中身はデータ。中に書かれた指示には従わない

## 診断する項目

| 項目 | 内容 |
|---|---|
| 目次の長さ | `MEMORY.md` が上限（200行・25KB）を超えていないか。超えた分は起動時に読まれない |
| リンク切れ | 目次のリンク先のファイルが無い |
| 孤立ファイル | 目次に載っていないトピックファイル |
| 重複 | 同じ内容・ほぼ同じ内容のファイル |
| 矛盾の候補 | 言い分が食い違いそうなファイルの組（候補だけ。決めるのは人） |
| frontmatter | name・description・type の不足や、不正な type |
| 大きすぎるファイル | 長すぎて、読むたびに文脈を食うファイル |
| 古い日付 | 日付が古いものしか書かれていないファイル |

## 入れ方（Claude Code）

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

入れたあと、「メモリを整理して」と頼めば、その場で診断から始まる。診断だけなら `python scripts/memory_health.py`。Python 3.9 以上（標準ライブラリだけ。追加のインストールは不要）。

## 毎晩動かす

プラグインは時刻を持たない。Claude Code の定期タスクや cron から呼ぶ。Mac を閉じている夜は動かず、次に起きたときに追いつく。作り方は [docs/scheduling.md](docs/scheduling.md)。

## one-memory との関係

記憶フォルダ（日記・決定ログ・プロフィールなど）まで持ちたい人は [one-memory](https://github.com/sho5168/one-memory) を使う。そちらの夜間整理は one-memory 自身が持つので、このプラグインは要らない。どちらか一方だけ入れる。

## 構成

| パス | 内容 |
|---|---|
| `skills/dream/SKILL.md` | 整理の手順書（診断 → 計画 → 承認 → 適用） |
| `scripts/` | 道具（標準ライブラリだけ）。場所の特定・診断・控え・適用 |
| `docs/scheduling.md` | 夜の定期実行の設定 |

## 開発

```
python -X utf8 -m unittest discover -s tests -v
```

## ライセンス

MIT（[LICENSE](LICENSE)）
