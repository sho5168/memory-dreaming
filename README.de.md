# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Ein Plugin, das den mit one-memory angelegten Gedächtnisordner über Nacht aufräumt.** Es holt vergessene Tagebucheinträge nach, verschiebt Gelerntes in den Gedächtnisordner, prüft auf Duplikate, zu große Dateien und Widersprüche und baut das Inhaltsverzeichnis samt Index neu auf (nächtliches Aufräumen = „Dreaming“).

> Der `dreaming`-Skill aus [one-memory](https://github.com/sho5168/one-memory), herausgelöst, damit er einzeln installiert werden kann. Er enthält kein Lesen/Schreiben von Gedächtnis im Gespräch, keine Ersteinrichtung und keine Hooks. Er beschränkt sich **allein auf das nächtliche Aufräumen**. (Die Anleitung selbst ist auf Japanisch verfasst.)

> Hinweis zur Übersetzung: Maßgeblich ist die japanische [README.md](README.md). Dieser Text ist eine Übersetzung und kann etwas hinterherhinken.

## Was es tut

![Ablauf des nächtlichen Aufräumens: Tagebuch nachholen, Gelerntes verschieben, aufräumen, Prüfnotizen schreiben, Index und boot.md neu aufbauen, berichten](docs/images/nightly-pass.svg)

Nach `skills/dreaming/SKILL.md` führt der Agent Folgendes aus:

1. **Nachholen**: Gespräche, die im Abschnitt „Log“ des Tagebuchs fehlen, werden aus den lokalen Gesprächsprotokollen ergänzt (`scripts/diary_backfill.py`; nur Claude Code; der vollständige Gesprächsverlauf wird nie gespeichert)
2. **Gelerntes verschieben**: aus dem Tagebuch-Log nach `profile/` und ähnliche Ordner (Privates wird nie verschoben)
3. **Aufräumen**: Duplikate zusammenführen, zu große Dateien aufteilen, Widersprüche markieren, alte Zeilen des Entscheidungslogs in Monatsdateien verschieben, Kopien von Synchronisierungskonflikten zusammenführen und gerätebezogene Journale zusammenlegen (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Es löscht nie Dateien und verwirft keine vorhandenen Zeilen; Widersprüche werden in die Prüfnotizen geschrieben, nicht korrigiert
4. **Neu aufbauen**: Inhaltsverzeichnis, `.agent/boot.md` und `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Voraussetzungen

- **Ein mit one-memory angelegter Gedächtnisordner** (gleicher Aufbau: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Dieses Plugin legt den Ordner nicht an; nutzen Sie dafür „Einrichtung starten“ von one-memory
- Python 3.9 oder neuer (nur Standardbibliothek; nichts zu installieren)
- Der Ordnerpfad wird wie bei one-memory gelesen: `vault` in `~/.work-agent/config.json` oder die Umgebungsvariable `WORK_AGENT_VAULT`

## Installation (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Danach „`dreaming の手順で夜間の整理をして`“ anfordern, um es einmal laufen zu lassen. Manifeste für Codex, Cursor und Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) liegen ebenfalls bei, getestet wurde aber hauptsächlich mit Claude Code.

## Jede Nacht ausführen

Das Plugin hat keine Uhr. Tragen Sie den Anfragetext „`dreaming の手順で夜間の整理をして`“ in die geplanten Aufgaben der Desktop-App ein, täglich um 3:00 Uhr (Standard). **Planen Sie den nächtlichen Lauf nur auf einem Rechner** (Aufräumen auf mehreren Rechnern gleichzeitig erzeugt Synchronisierungskonflikte). Zum Einrichten, zu den Berechtigungen und zur Kontrolle siehe [docs/scheduling.md](docs/scheduling.md) (auf Japanisch).

## Beziehung zu one-memory (verschachtelt)

**one-memory bringt den `dreaming`-Skill und die Skripte dieses Plugins mit** (one-memory = memory-dreaming + der Rest), daher brauchen one-memory-Nutzer dieses Plugin nicht. Wer nur das nächtliche Aufräumen möchte, installiert dieses Plugin einzeln. **Installieren Sie nur eines von beiden**: Mit beiden liegen zwei gleichnamige `dreaming`-Skills nebeneinander (dann memory-dreaming entfernen). Legen Sie auch keinen zweiten nächtlichen Zeitplan an. Eine Ebene weiter außen **bringt personal-work-agent one-memory mit** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, drei Ebenen). Installieren Sie nur eines der drei.

![Verschachtelte Beziehung: personal-work-agent enthält one-memory, das memory-dreaming enthält (den Dreaming-Skill und gemeinsame Skripte). Das innere Repository ist die maßgebliche Quelle und wird mit sync_dreaming.py und sync_one_memory.py nach außen übernommen. Nur eines der drei installieren](docs/images/nested.svg)

**Dieses Repository ist die maßgebliche Quelle.** Die Dreaming-Anleitung und die Skripte hier werden hier korrigiert. Zum Übernehmen nach one-memory führen Sie in einem one-memory-Checkout `python tools/sync_dreaming.py --from <Pfad dieses Repositorys>` aus (die mitgelieferten Kopien in one-memory nicht direkt bearbeiten). Was ein äußeres Plugin ergänzen möchte, kommt nicht in die gemeinsamen Skripte hier, sondern über eine kleine, feste Menge von Erweiterungspunkten (`scripts/memory_extension.py`; der Vertrag steht in [docs/extension.md](docs/extension.md)).

## Aufbau

| Pfad | Inhalt |
|---|---|
| `skills/dreaming/SKILL.md` | Die Anleitung für das nächtliche Aufräumen |
| `skills/dreaming/references/` | Die Leitfäden zum Lesen/Schreiben (`memory-conventions`) und zum Verzeichnisformat (`memory-index`). Gleicher Inhalt wie in one-memory |
| `scripts/` | Werkzeuge, die die Anleitung aufruft (nur Standardbibliothek). Maßgeblich ist die Fassung hier (wird in one-memory mitgeliefert) |
| `templates/`・`examples/sample-vault/` | Minimale Vorlagen und Beispiel für die Tests (ein fiktiver Gedächtnisordner) |
| `docs/scheduling.md` | Einrichtung der zeitgesteuerten Ausführung |

## Entwicklung

```
python -X utf8 -m unittest discover -s tests -v
```

Maßgeblich für `skills/dreaming/` und `scripts/` ist dieses Repository. Hier korrigieren, dann in one-memory `tools/sync_dreaming.py` ausführen, um die mitgelieferten Kopien zu aktualisieren.

## Lizenz

MIT ([LICENSE](LICENSE))
