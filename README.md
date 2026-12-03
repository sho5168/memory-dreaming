# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**one-memory で作った記憶フォルダを、夜のあいだに整えるプラグイン。** 日記の書き忘れを拾い直し、学びを記憶フォルダへ移し、重複・肥大・矛盾を点検して、目次と索引を作り直す（夜間の整理＝ドリーミング）。

> [one-memory](https://github.com/sho5168/one-memory) の `dreaming` スキルだけを切り出して、単体で入れられるようにしたもの。会話中の記憶の読み書き・初回設定・フックなどは持たない。**夜間の整理だけ**に絞った部品。

## 何をするか

![夜間の整理の流れ：日記の拾い直し、学びの移動、掃除、確認メモ、目次と索引の作り直し、報告の順に進む](docs/images/nightly-pass.svg)

`dreaming` の手順書（`skills/dreaming/SKILL.md`）に従って、エージェントが次を行う。

1. **拾い直す**：書き忘れた会話を、ローカルの会話ログから探して日記の「ログ」節へ補う（`scripts/diary_backfill.py`。Claude Code のみ。会話の全文は保存しない）
2. **学びを移す**：日記のログから、仕事の進め方・好み・決定などを `profile/` などへ移す。私的なことは移さない
3. **掃除する**：重複の統合・肥大の分割・矛盾の検出・決定ログの月送り・同期の競合コピーの統合・台帳の合流（`vault_check.py`、`decisions_rollover.py`、`conflict_merge.py`、`ledger_fold.py`）。ファイルは消さず、既存の文も落とさない。矛盾は直さず確認メモに書く
4. **作り直す**：目次、`.agent/boot.md`、`.agent/build/`（索引と要約）を作り直す（`memory_boot.py`、`memory_compile.py`）

## 前提

- **one-memory で作った記憶フォルダ**（`settings.md`・`decisions.md`・`diary/`・`review-notes.md` などの同じ構成）。このプラグインは記憶フォルダを作らない。作るには one-memory の「設定を始める」を使う
- Python 3.9 以上（標準ライブラリだけ。追加のインストールは不要）
- 記憶フォルダの場所は、one-memory と同じく `~/.work-agent/config.json` の `vault`（環境変数 `WORK_AGENT_VAULT` でもよい）で読む

## 入れ方（Claude Code）

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

入れたあと、「`dreaming の手順で夜間の整理をして`」と頼めば、その場で1回動く。Codex・Cursor・Antigravity 用のマニフェスト（`.codex-plugin/`・`.cursor-plugin/`・`.antigravity-plugin/`・`.agents/plugins/`）も入れてあるが、動作の確認は Claude Code が中心。

## 毎晩動かす

プラグインは時刻を持たない。デスクトップアプリの定期実行に、依頼文「`dreaming の手順で夜間の整理をして`」を毎日3:00（既定）で登録する。**夜間の定期実行は1台のPCだけに設定する**（複数のPCで同時に整理すると、同期の競合ができる）。作り方・許可・確かめ方は [docs/scheduling.md](docs/scheduling.md)。

## one-memory との関係（入れ子）

**one-memory は、このプラグインの `dreaming` スキルとスクリプトを同梱している**（one-memory ＝ memory-dreaming ＋ それ以外）。one-memory を使う人は、このプラグインを入れなくてよい。夜間の整理だけがほしい人が、このプラグインを単体で入れる。**どちらか一方だけ入れる**（両方入れると同じ名前の `dreaming` スキルが2つ並ぶ。その場合は memory-dreaming を外す）。夜間の定期実行も、重ねて作らない。 さらに外側では、**personal-work-agent が one-memory を同梱している**（personal-work-agent ⊃ one-memory ⊃ memory-dreaming の3段の入れ子）。3つのうち、どれか1つだけ入れる。

![入れ子の関係：personal-work-agent が one-memory を、one-memory が memory-dreaming（dreaming スキルと共有スクリプト）を含む。正本は内側のリポジトリで、sync_dreaming.py と sync_one_memory.py で外側へ写す。3つのうち1つだけ入れる](docs/images/nested.svg)

**このリポジトリが正本**。`dreaming` の手順書と、ここにあるスクリプトは、ここで直す。one-memory へは、one-memory のチェックアウトで `python tools/sync_dreaming.py --from <このリポジトリのパス>` を実行して写す（one-memory 側で直接直さない）。 外側のプラグインが足したい機能は、このリポジトリの共有スクリプトに入れず、決まった小さな差し込み口（`scripts/memory_extension.py`。契約は [docs/extension.md](docs/extension.md)）から足す。

## 構成

| パス | 内容 |
|---|---|
| `skills/dreaming/SKILL.md` | 夜間の整理の手順書 |
| `skills/dreaming/references/` | 読み書きの作法（`memory-conventions.md`）と目次の形式（`memory-index.md`）。one-memory の手順書と同じ内容 |
| `scripts/` | 手順書が呼ぶ道具（標準ライブラリだけ）。正本はここ（one-memory へ同梱される） |
| `templates/`・`examples/sample-vault/` | テストが使う最小の雛形と見本（架空の記憶フォルダ） |
| `docs/scheduling.md` | 定期実行の設定 |

## 開発

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/` と `scripts/` の正本はこのリポジトリ。ここで直してから、one-memory で `tools/sync_dreaming.py` を実行して同梱分を更新する。

## ライセンス

MIT（[LICENSE](LICENSE)）
