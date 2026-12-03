# CLAUDE.md — memory-dreaming

one-memory の `dreaming`（夜間の記憶の整理）だけを切り出した、単体の Claude Code プラグイン。one-memory が作った記憶フォルダに対して動く。

## ルール

- フォルダ名・ファイル名は英語
- Python 3.9 互換、標準ライブラリだけ（新しい依存は足さない）
- 個人の値（メールアドレス・ID・Drive のファイルID・実名など）をコード・テスト・文書に書かない
- プラグインだけで完結させる。MCP サーバー・フック・コマンドは持たない
- `scripts/` は one-memory が出どころ。one-memory 側で直したら同じ変更をここへ入れる（逆も同じ）。意味を変えない限り、スクリプトはそのまま保つ
- `skills/dreaming/references/` は one-memory の `memory-conventions`・`memory-index` の複製。こちらも出どころに合わせる
- 記憶フォルダを作る・設定する機能は持たない（one-memory の仕事）。文言で one-memory の設定を案内するのはよい

## 確認

```
python -X utf8 -m unittest discover -s tests -v
```
