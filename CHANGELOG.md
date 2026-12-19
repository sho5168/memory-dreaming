# 変更履歴

版ごとに、新しいものを上に書きます。どの版にも「既存ユーザーへの影響」の行を必ず付けます（`なし` / `自動で移行` / `操作が必要（…手順…）` のどれか）。点検は `tests/test_changelog.py` が行います。

## 1.10.1

- 外部レビューで見つかった不具合の修正。Codex のメモリで、セッション開始の点検が、Codex にはない目次の行数・バイトの上限を当てて間引きを外し、誤って警告していたのを直した。あわせて、Codex が整理の対象にしないフォルダ・ファイル（`rollout_summaries/`・`skills/`・`raw_memories.md`・`memory_summary.md`）を、メモリの大きさの見積もりに数えないようにした。Claude Code のメモリの動きは変えていない。モデルが読む文は変えていない
- 既存ユーザーへの影響: なし

## 1.10.0

- モデルが読む文（`rules/AGENTS.md`・`skills/*/SKILL.md`・`memory_hook.py --conductor` が渡すフック文、およびそこから作る `rules/memory-dreaming.mdc`・`skills/using-memory-dreaming/SKILL.md`）から、強い言い方（「必ず」と、強調の太字 `**…**`）を減らし、規則に短い理由を添えた。安全の約束（控え・archive・dry-run・承認の印）の中身は変えない。`tests/test_calm_wording.py` を足し、強い言い方を増やさないよう点検する（許す数は 0）。動きは変わらない
- 既存ユーザーへの影響: なし

## 1.9.0

- 手順書 `skills/dream/SKILL.md` の計画の方針に、「進行中の1つの仕事についての複数のノートを1つのトピックノートへ統合するとき」の見出しの案を足した（目的 / 制約と好み / 進み具合（済み・途中・止まっている）/ 決めたこと / 次の一歩 / 欠かせない文脈。当てはまるものだけ使う）。あわせて、正確なパス・関数名・エラー文・利用者の要望と未解決の依頼を残す、書かれていないことは足さない、もう当てはまらない細部は落とす、という規則を明記した。
- CLAUDE.md のルールに、モデルが読む文（`rules/AGENTS.md`・SKILL.md・`memory_hook.py --conductor` のフック文）は別の作業のついでに変えず、専用の PR で変える、を足した
- 既存ユーザーへの影響: なし

## 1.8.1

- 説明文を直した。マニフェスト（`.claude-plugin`・`.codex-plugin`・`.cursor-plugin`・`.antigravity-plugin`）・README（12言語）の冒頭・CLAUDE.md・CONTRIBUTING.md・SECURITY.md が「Claude Code 自身のメモリ」だけを書いていて、Claude Code 専用に読めた。いまの対象（Claude Code と Codex のメモリ）と入れられる入口（Claude Code・Codex・Cursor・Antigravity）に合わせた。キーワードに `codex` を足した。動きは変わらない
- 既存ユーザーへの影響: なし

## 1.8.0

- 指揮の1枚 `rules/AGENTS.md` から、スキル `skills/using-memory-dreaming/SKILL.md` も作るようにした（`scripts/conductor.py --write` が `.mdc` と一緒に作り、`--check` が両方を点検する。`skill_text()` を追加）。フックが働かない入口でも、名前で読み込めば、役割・使い所・守ること・出力の規則をまとめて読める。手で直さない。`rules/AGENTS.md` の使い所の節に1行足した
- 既存ユーザーへの影響: なし

## 1.7.0

- 指揮の1枚 `rules/AGENTS.md`（役割・手順書の使い所・守ること・出力の規則）を足した。Cursor は `rules/memory-dreaming.mdc`（`scripts/conductor.py --write` で作る。`.cursor-plugin/plugin.json` に `"rules": "./rules/"`）、Antigravity は `rules/AGENTS.md` を常時ルールとして読む。Claude Code はプラグイン同梱の CLAUDE.md を読まないため、`hooks/hooks.json` の session-start に `--conductor` を付け、毎回、短い指揮の文（役割・使い所・守ること、1200字以内）を文脈の先頭へ足す。点検の案内が要るときは、その前に並べる。読み取り専用・終了コード0・`{"hooks": false}` で全部止まる点は変わらない。`session_start(event, host=, conductor=False)` の既定は従来どおりで、同梱版（one-memory・personal-work-agent）の呼び出しには影響しない
- README・CLAUDE.md・docs から、終了した Gemini CLI の記述を外した。「この版の対象は Claude Code だけ」の古い記述を、Claude Code と Codex のメモリに直した
- 既存ユーザーへの影響: なし

## 1.6.0

- 書き出しの仕組みをやめた。このリポジトリは personal-work-agent から書き出した生成物ではなく、独立した単体のリポジトリになり、ここで直接直す。`EXPORTED_FROM.json` と `tests/test_exported_from_pwa.py` を外し、`CLAUDE.md`・`CONTRIBUTING.md` の「正本は personal-work-agent・ここでは直さない」の記述を改めた。one-memory と personal-work-agent は似たスクリプトを自分の写しとして同梱していて、写しは別々に保守する（書き出しの仕組みは開発用で、利用者の動きは変わらない）
- 既存ユーザーへの影響: なし

## 1.5.0

- Codex のメモリ（`$CODEX_HOME` か `~/.codex` の下の `memories/`、無ければ `memories_v2/`）も整える対象にした。ホストごとの違いは `scripts/claude_memory.py` の `projects()`（`host` 欄）に集め、点検・控え・適用・承認の印は Claude Code と同じ仕組み。Codex のメモリは Codex が作る生成物なので、読むだけが基本。`rollout_summaries/`・`skills/`・`raw_memories.md`・`memory_summary.md` は触らない。frontmatter・目次の上限は当てない。適用は `auto` モードでも承認の印が毎回要る。控えは `backups/codex/`。`{"codex": false}`（`~/.claude/memory-dreaming/settings.json`）で対象から外せる。`memory_hook.py` の `session_start(event, host=)` が入口ごとのメモリを点検できるようにした（Codex 用の登録は personal-work-agent・one-memory の `hook.py` 側。単体のフックは Claude Code のまま）。Codex のメモリがある人は、点検の一覧に `codex` が増える
- 既存ユーザーへの影響: なし

## 1.4.0

- このリポジトリは、[personal-work-agent](https://github.com/sho5168/personal-work-agent) の `export/memory-dreaming/` から書き出す生成物になった。正本は personal-work-agent だけで、ここでは直さない（`EXPORTED_FROM.json` に全ファイルの sha256 を記録し、`tests/test_exported_from_pwa.py` が直接の変更を見つけて落とす）。これまでの「ここが正本で、one-memory へ同期する」は止めた
- `CLAUDE.md`・`CONTRIBUTING.md` を新しい向きに直した。スクリプトと手順書の中身・設定の場所は変わらない（作り方だけが変わった）
- 既存ユーザーへの影響: なし

## 1.3.0

- 更新の安全: 変更履歴（このファイル）と影響欄の点検、互換の一覧（`docs/compat.md`）、既存ユーザーの状態からの試験（`tests/test_upgrade.py`）を足した。
- 既存ユーザーへの影響: なし

## 1.2.2

- 監査の強化: 計画の project 欄・制御文字・Windows の末尾の点・承認の印の扱いを厳しくした。
- 既存ユーザーへの影響: なし

## 1.2.1

- 監査の指摘: 計画の対象フォルダを自動メモリに限った。
- 既存ユーザーへの影響: なし

## 1.2.0

- フックの二重実行を防ぎ、dream の説明を整えた。
- 既存ユーザーへの影響: なし
