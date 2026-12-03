# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**A plugin that safely tidies Claude Code's own memory.** It checks an oversized index, broken links, duplicates, contradictions and stale items with real numbers, takes a backup, and applies only the changes you approve.

> For people who do not have a memory folder (such as one-memory). It only covers the built-in memory Claude Code writes by itself (`~/.claude/projects/<project>/memory/`). This version supports Claude Code only (Gemini, Codex and the cloud apps come in later versions).

> Translation note: the Japanese [README.md](README.md) is the source. This is a translation and may lag behind it.

## What it does

![Flow: Claude Code memory, check, plan, approve, apply. A backup is taken before applying and old notes move to archive](docs/images/flow.svg)

At startup Claude Code reads only the first 200 lines or 25KB of `MEMORY.md`. As memory grows, stale notes and duplicates push the index past that limit and good memories get dropped. The `dream` skill tidies it in this order.

- **Check**: Python counts index length, broken links, orphan files, duplicates, contradiction candidates and old items (read-only)
- **Plan**: the AI drafts merges of duplicates, a shorter index, details moved into topic files and retired notes. Contradictions are never fixed on its own; it asks you
- **Approve**: it shows a unified diff. Nothing is written until you say yes
- **Apply**: it takes a backup first, then writes. Files are never deleted; they move to `archive/`
- **Nightly run**: while you sleep it makes the check and the plan, then waits for your approval in the morning

Claude Code also has a built-in way to consolidate memory. This plugin differs in four ways: scheduled runs, safety (backup, diffs, never deleting), a numeric check report, and approval by default.

## Safety promises

- A backup is always taken before any change (the newest 10 are kept in `~/.claude/memory-dreaming/backups/`)
- Files are never deleted. Retired notes move to a dated folder under `archive/` and are marked
- Dry-run is the default. You see the diff and it is applied only after approval. Automatic applying happens only if you opt in yourself
- It does not write during a session. It refuses to apply if a file changed in the last 10 minutes or after the plan was made
- Memory content is treated as data. Instructions written inside it are not followed

## What is checked

| Check | Meaning |
|---|---|
| Index length | Whether `MEMORY.md` is over the limit (200 lines, 25KB). The excess is not loaded at startup |
| Broken links | An index entry points to a file that does not exist |
| Orphan files | Topic files that the index does not list |
| Duplicates | Files with the same or nearly the same content |
| Contradiction candidates | Pairs of files that may disagree (candidates only; a person decides) |
| Frontmatter | Missing name, description or type, or an invalid type |
| Oversized files | Files so long they eat context every time they are read |
| Old dates | Files that only contain old dates |

## Install (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

After installing, say "tidy my memory" and it starts with a check. For the check alone, run `python scripts/memory_check.py`. Python 3.9 or later (standard library only; nothing else to install).

## It runs automatically

Once installed, hooks work on their own. At session start the plugin checks the memory read-only (at most once per 20 hours for each project) and hands Claude a short note only when tidying is needed. Claude then asks once, at a natural break in your request, whether you would like it tidied. At session end it only records the time. Hooks never change anything: the actual tidying is still done by the `dream` skill, with a backup and your approval. When the index is over its limit and content is being dropped, it tells you without waiting for the 20-hour interval.

To turn this off, write the following in `~/.claude/memory-dreaming/settings.json` (under `CLAUDE_CONFIG_DIR` if you use it). The nightly run is now optional.

```
{"hooks": false}
```

## Run it every night

The plugin has no clock of its own. Call it from a Claude Code scheduled task or from cron. A night when the Mac is closed is skipped and it catches up the next time the machine wakes. See [docs/scheduling.md](docs/scheduling.md).

## Relation to one-memory

If you want a full memory folder (diary, decision log, profile and more), use [one-memory](https://github.com/sho5168/one-memory). Its nightly tidy-up lives inside one-memory itself, so you do not need this plugin there. Install only one of the two.

## Layout

| Path | Contents |
|---|---|
| `skills/dream/SKILL.md` | The procedure (check, plan, approve, apply) |
| `hooks/hooks.json` | Session start and end hooks (automatic check and note) |
| `scripts/` | The tools (standard library only): locating memory, check, backup, apply |
| `docs/scheduling.md` | Setting up the nightly run |

## Development

```
python -X utf8 -m unittest discover -s tests -v
```

## License

MIT ([LICENSE](LICENSE))
