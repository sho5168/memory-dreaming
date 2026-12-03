# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**A plugin that tidies a one-memory memory folder overnight.** It backfills diary entries you forgot to write, moves learnings into the memory folder, checks for duplicates, oversized files and contradictions, and rebuilds the index ("dreaming").

> The `dreaming` skill split out of [one-memory](https://github.com/sho5168/one-memory) so it can be installed on its own. It has no in-conversation memory reading/writing, no setup flow and no hooks. It only does the **nightly pass**. (The instructions themselves are written in Japanese.)

> Translation note: the Japanese [README.md](README.md) is the source. This is a translation and may lag behind it.

## What it does

![The nightly pass in order: backfill the diary, move learnings, clean up, write review notes, rebuild the index and boot.md, report](docs/images/nightly-pass.svg)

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

Then ask "`dreaming の手順で夜間の整理をして`" to run it once. Manifests for Codex, Cursor and Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) are included, but Claude Code is the main tested target.

## Run it nightly

The plugin has no clock. Register the request text `dreaming の手順で夜間の整理をして` with your desktop app's scheduled tasks, daily at 3:00 by default. **Schedule it on one machine only**: running it on several machines at once creates sync conflicts. For how to create it, permissions and checks, see [docs/scheduling.md](docs/scheduling.md) (Japanese).

## Relationship with one-memory (nested)

**one-memory bundles this plugin's `dreaming` skill and scripts** (one-memory = memory-dreaming + the rest), so one-memory users do not need this plugin. Install this one on its own only if you just want the nightly pass. **Install only one of the two**: with both, two `dreaming` skills sit side by side (if so, uninstall memory-dreaming). Do not create two nightly schedules either. One level further out, **personal-work-agent bundles one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, three levels). Install only one of the three.

![Nested relationship: personal-work-agent contains one-memory, which contains memory-dreaming (the dreaming skill and shared scripts). The inner repository is the source of truth and is copied outward with sync_dreaming.py and sync_one_memory.py. Install only one of the three](docs/images/nested.svg)

**This repository is the source of truth.** Fix the dreaming skill and the scripts here, then sync them into one-memory by running `python tools/sync_dreaming.py --from <path to this repo>` in a one-memory checkout (do not edit the vendored copies in one-memory directly). Features an outer plugin wants to add do not go into the shared scripts here; they are added through a small, fixed set of extension points (`scripts/memory_extension.py`; the contract is in [docs/extension.md](docs/extension.md)).

## Layout

| Path | Contents |
|---|---|
| `skills/dreaming/SKILL.md` | The nightly procedure |
| `skills/dreaming/references/` | The `memory-conventions` and `memory-index` guides (same content as in one-memory) |
| `scripts/` | Tools the procedure calls (stdlib only); source of truth here (bundled into one-memory) |
| `templates/`・`examples/sample-vault/` | Minimal fixtures used by the tests (a fictional memory folder) |
| `docs/scheduling.md` | Scheduling guide |

## Development

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/` and `scripts/` originate here. Fix them here, then run `tools/sync_dreaming.py` in one-memory to update the bundled copies.

## License

MIT ([LICENSE](LICENSE))
