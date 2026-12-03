# CLAUDE.md — memory-dreaming

one-memory の `dreaming`（夜間の記憶の整理）だけを切り出した、単体の Claude Code プラグイン。one-memory が作った記憶フォルダに対して動く。

## ルール

- フォルダ名・ファイル名は英語
- Python 3.9 互換、標準ライブラリだけ（新しい依存は足さない）
- 個人の値（メールアドレス・ID・Drive のファイルID・実名など）をコード・テスト・文書に書かない
- プラグインだけで完結させる。MCP サーバー・フック・コマンドは持たない
- **このリポジトリが `dreaming` スキル（`SKILL.md`・`references/`）と `scripts/` の正本**。one-memory はこれを入れ子で同梱する（one-memory ＝ memory-dreaming ＋ それ以外）。ここで直し、one-memory のチェックアウトで `python tools/sync_dreaming.py --from <ここ>` を実行して写す。one-memory 側で直接直さない
- `SKILL.md` は、どちらのプラグインが持っていても動くように書く（スクリプトの場所は両方のプラグイン名を挙げ、参照は `references/...` と書く）
- 利用者は memory-dreaming か one-memory のどちらか一方だけ入れる（両方だと `dreaming` が2つ並ぶ）
- 記憶フォルダを作る・設定する機能は持たない（one-memory の仕事）。文言で one-memory の設定を案内するのはよい

## 確認

```
python -X utf8 -m unittest discover -s tests -v
```
