# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md)

**A plugin that tidies a one-memory memory folder overnight.** It backfills diary entries you forgot to write, moves learnings into the memory folder, checks for duplicates, oversized files and contradictions, and rebuilds the index ("dreaming").

> The `dreaming` skill split out of [one-memory](https://github.com/sho5168/one-memory) so it can be installed on its own. It has no in-conversation memory reading/writing, no setup flow and no hooks. It only does the nightly pass. (The instructions themselves are written in Japanese.)

## What it does

Following `skills/dreaming/SKILL.md`, the agent:

1. **Backfills** conversations missing from the diary log, from local conversation logs (`scripts/diary_backfill.py`; Claude Code only; full transcripts are never stored)
2. **Moves learnings** from the diary log into `profile/` and similar folders (private matters are never moved)
3. **Cleans up**: merges duplicates, splits oversized files, flags contradictions, rolls old decision-log lines into monthly files, merges sync-conflict copies, folds per-device ledgers (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). It never deletes files or drops existing lines; contradictions are written to the review notes, not fixed
4. **Rebuilds** the index, `.agent/boot.md` and `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Requirements

- **A memory folder set up by one-memory** (same layout: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). This plugin does not create the folder; use one-memory's "start setup" for that
- Python 3.9+ (standard library only; nothing to install)
- The folder location is read the same way as in one-memory: `vault` in `~/.work-agent/config.json`, or the `WORK_AGENT_VAULT` environment variable

## Install (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Then ask "`dreaming の手順で夜間の整理をして`" to run it once. Manifests for Codex, Cursor and Antigravity are included, but Claude Code is the main tested target.

## Run it nightly

The plugin has no clock. Register the request text `dreaming の手順で夜間の整理をして` with your desktop app's scheduled tasks, daily at 3:00 by default. **Schedule it on one machine only**: running it on several machines at once creates sync conflicts. See [docs/scheduling.md](docs/scheduling.md) (Japanese).

## Caution: overlap with one-memory

If your version of one-memory still ships its own `dreaming` skill, installing both puts two skills with the same name side by side, and it is unclear which one runs. Use only one of them (once one-memory drops its copy, simply add this plugin). Do not create two nightly schedules either.

## Layout

| Path | Contents |
|---|---|
| `skills/dreaming/SKILL.md` | The nightly procedure |
| `skills/dreaming/references/` | Copies of one-memory's `memory-conventions` and `memory-index` guides |
| `scripts/` | Tools the procedure calls (stdlib only); originate from the same-named scripts in one-memory |
| `templates/`, `examples/sample-vault/` | Minimal fixtures used by the tests (a fictional memory folder) |
| `docs/scheduling.md` | Scheduling guide |

## Development

```
python -X utf8 -m unittest discover -s tests -v
```

`scripts/` is imported from one-memory. When a script is fixed in one place, apply the same change to the other.

## License

MIT ([LICENSE](LICENSE))
