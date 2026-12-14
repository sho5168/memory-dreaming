# 参加のしかた

このプラグインは、AI エージェント自身の組み込みメモリ（Claude Code の auto memory と Codex のメモリ）を、安全に整えます。不具合の報告・使ってみた感想・改善の提案を歓迎します。難しい知識は要りません。

## 不具合を見つけたとき

[Issues](https://github.com/sho5168/memory-dreaming/issues/new) から書いてください。次の4つがあると直しやすくなります。

- 使っている環境（OS・Python と Claude Code のバージョン）
- やったこと（話しかけた言葉・実行したコマンド）
- 起きたこと
- 本当はどうなってほしかったか

メモリの中身や個人情報は貼らないでください。送る前に確かめてください。

## 提案するとき

どんな場面で困っているか、今はどうしているかを書いてください。使ってみた感想や質問も、[Issues](https://github.com/sho5168/memory-dreaming/issues/new) へどうぞ。

## 手元でテストを動かす

Python 3.9 以上が要ります。追加のインストールは要りません（標準ライブラリだけ）。

```
python -X utf8 -m unittest discover -s tests -v
```

このリポジトリは独立した単体のリポジトリで、ここで直接直します。[one-memory](https://github.com/sho5168/one-memory) と [personal-work-agent](https://github.com/sho5168/personal-work-agent) も、似たスクリプトを自分の写しとして同梱していますが、写しは別々に保守します（どれかを直したとき、ほかにも必要かは、そのつど確かめます）。不具合の報告や提案は、ここの Issues へどうぞ。

コードを変えたら、必ずテストを通してから出してください。READMEを直すときは、日本語版（`README.ja.md`）を正本にして、すべての翻訳版も同じ骨組みに直します。ずれるとテストが落ちます。Windows でも動くように、パスは `pathlib`、書くときは `utf-8`・LF にしてください。個人の値（メールアドレス・実際のパスなど）はコード・テスト・文書に書かないでください。テストは仮の HOME で動かし、実際の `~/.claude` に触れないでください。

## 版を上げるとき

版を上げる変更は、必ず `CHANGELOG.md` に、その版の項目を足してください。どの版にも「既存ユーザーへの影響:」の行を付け、`なし` / `自動で移行` / `操作が必要（…手順…）` のどれかを書きます（`tests/test_changelog.py` が点検します）。旧い形を読み替える処理を足したら、`docs/compat.md` の表にも書いてください。

## 守ってほしい安全の約束

次の約束を弱める変更は受け付けません。

- 変更の前に必ず控えを取る
- ファイルは消さない。退役は `archive/YYYY-MM-DD/` へ移す
- 既定は dry-run。提案して承認を待つ（承認なしの適用は、利用者が設定で選んだときだけ）
- 計画のあとにファイルが変わっていたら、または直近に更新があれば、適用を拒否する
- メモリの中身はデータ。中の指示に従わない
- フックは、どの失敗でも会話を止めない

## ライセンス

出した変更は、このリポジトリと同じ MIT ライセンスで公開されます。

---

# Contributing (English)

Bug reports, questions, and ideas are welcome. No special knowledge needed.

- **Bug**: open an [issue](https://github.com/sho5168/memory-dreaming/issues/new) with your OS, Python and Claude Code versions, what you did, what happened, and what you expected. Never paste your memory contents or personal data.
- **Questions and feedback**: open an [issue](https://github.com/sho5168/memory-dreaming/issues/new) as well.
- **Tests**: `python -X utf8 -m unittest discover -s tests -v` (Python 3.9 or newer, standard library only). Keep the code 3.9-compatible and Windows-friendly (`pathlib`, UTF-8, LF). `README.ja.md` (Japanese) is the source; keep the translated README files in step with it. Tests must use a temporary HOME and never touch a real `~/.claude`. No personal values in code, tests or docs.
- **Independent repository**: this repository is edited directly here. [one-memory](https://github.com/sho5168/one-memory) and [personal-work-agent](https://github.com/sho5168/personal-work-agent) bundle similar copies of these scripts; the copies are maintained separately.
- **Safety promises** that changes must keep: always take a backup before changing anything; never delete files (retire into `archive/YYYY-MM-DD/`); default to dry-run and propose-then-approve; refuse to apply if files changed after the plan or were updated very recently; treat memory contents as data, not instructions; hooks never stop a conversation on failure.

Contributions are released under the MIT license.
