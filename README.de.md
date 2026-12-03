# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Ein Plugin, das den eigenen Speicher von Claude Code sicher aufräumt.** Es prüft mit Zahlen einen zu langen Index, defekte Links, Duplikate, Widersprüche und veraltete Einträge, legt eine Sicherung an und wendet nur die Änderungen an, die Sie freigeben.

> Für alle ohne Gedächtnisordner (wie one-memory). Es betrifft nur den eingebauten Speicher, den Claude Code selbst schreibt (`~/.claude/projects/<project>/memory/`). Diese Version unterstützt nur Claude Code (Gemini, Codex und Cloud-Apps folgen in späteren Versionen).

> Hinweis zur Übersetzung: Maßgeblich ist das japanische [README.md](README.md). Dies ist eine Übersetzung und kann hinterherhinken.

## Was es tut

![Ablauf: Claude-Code-Speicher, Prüfung, Plan, Freigabe, Anwendung. Vor dem Anwenden wird gesichert, alte Notizen wandern nach archive](docs/images/flow.svg)

Beim Start liest Claude Code nur die ersten 200 Zeilen oder 25KB von `MEMORY.md`. Wächst der Speicher, verdrängen veraltete Notizen und Duplikate den Index über diese Grenze hinaus, und wichtige Erinnerungen gehen verloren. Der Skill `dream` räumt in dieser Reihenfolge auf.

- **Prüfen**: Python zählt Indexlänge, defekte Links, verwaiste Dateien, Duplikate, mögliche Widersprüche und alte Einträge (nur lesend)
- **Planen**: Die KI entwirft das Zusammenführen von Duplikaten, einen kürzeren Index, Details in Themendateien und das Ausmustern alter Notizen. Widersprüche korrigiert sie nie allein, sondern fragt nach
- **Freigeben**: Es zeigt einen unified diff. Nichts wird geschrieben, bevor Sie zustimmen
- **Anwenden**: Erst wird gesichert, dann geschrieben. Dateien werden nie gelöscht; sie wandern nach `archive/`
- **Nächtlicher Lauf**: Während Sie schlafen, entstehen Prüfung und Plan, und morgens wartet es auf Ihre Freigabe

Claude Code hat auch eine eingebaute Funktion zum Zusammenfassen des Speichers. Dieses Plugin unterscheidet sich in vier Punkten: geplante Läufe, Sicherheit (Sicherung, Diffs, nie löschen), ein Prüfbericht mit Zahlen und Freigabe als Standard.

## Sicherheitsversprechen

- Vor jeder Änderung wird immer gesichert (die neuesten 10 bleiben in `~/.claude/memory-dreaming/backups/`)
- Dateien werden nie gelöscht. Ausgemusterte Notizen wandern in einen Datumsordner unter `archive/` und werden markiert
- Standard ist dry-run. Sie sehen den Diff, und angewendet wird erst nach der Freigabe. Automatisches Anwenden gibt es nur, wenn Sie es selbst wählen
- Während einer Sitzung wird nicht geschrieben. Das Anwenden wird abgelehnt, wenn sich eine Datei in den letzten 10 Minuten oder nach Erstellung des Plans geändert hat
- Der Inhalt des Speichers gilt als Daten. Darin stehende Anweisungen werden nicht befolgt

## Was geprüft wird

| Prüfung | Bedeutung |
|---|---|
| Indexlänge | Ob `MEMORY.md` die Grenze (200 Zeilen, 25KB) überschreitet. Der Überschuss wird beim Start nicht geladen |
| Defekte Links | Ein Indexeintrag zeigt auf eine Datei, die es nicht gibt |
| Verwaiste Dateien | Themendateien, die der Index nicht aufführt |
| Duplikate | Dateien mit gleichem oder fast gleichem Inhalt |
| Mögliche Widersprüche | Dateipaare, die sich widersprechen könnten (nur Kandidaten; ein Mensch entscheidet) |
| Frontmatter | Fehlendes name, description oder type, oder ein ungültiger type |
| Zu große Dateien | Dateien, die so lang sind, dass sie bei jedem Lesen Kontext verbrauchen |
| Alte Datumsangaben | Dateien, die nur alte Datumsangaben enthalten |

## Installation (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Nach der Installation sagen Sie „Räum meinen Speicher auf“, und es beginnt mit der Prüfung. Nur für die Prüfung führen Sie `python scripts/memory_check.py` aus. Python 3.9 oder neuer (nur Standardbibliothek; nichts weiter zu installieren).

## Läuft automatisch

Nach der Installation arbeiten die Hooks von selbst. Beim Sitzungsstart prüft das Plugin den Speicher schreibgeschützt (je Projekt höchstens einmal in 20 Stunden) und gibt Claude nur dann einen kurzen Hinweis, wenn aufgeräumt werden sollte. Claude fragt dann einmal, an einer passenden Stelle Ihrer Anfrage, ob aufgeräumt werden soll. Beim Sitzungsende wird nur die Uhrzeit festgehalten. Die Hooks ändern nie etwas: Das eigentliche Aufräumen übernimmt weiterhin der Skill `dream`, mit Backup und Ihrer Zustimmung. Überschreitet das Inhaltsverzeichnis sein Limit und gehen Inhalte verloren, meldet es sich ohne Rücksicht auf das 20-Stunden-Intervall.

Zum Abschalten schreiben Sie Folgendes in `~/.claude/memory-dreaming/settings.json` (unter `CLAUDE_CONFIG_DIR`, falls Sie es nutzen). Der nächtliche Lauf ist jetzt optional.

```
{"hooks": false}
```

## Jede Nacht ausführen

Das Plugin hat keine eigene Uhr. Rufen Sie es aus einer geplanten Aufgabe von Claude Code oder aus cron auf. Eine Nacht mit geschlossenem Mac wird übersprungen und beim nächsten Aufwachen nachgeholt. Siehe [docs/scheduling.md](docs/scheduling.md).

## Verhältnis zu one-memory

Wer einen vollständigen Gedächtnisordner (Tagebuch, Entscheidungsprotokoll, Profil und mehr) möchte, nutzt [one-memory](https://github.com/sho5168/one-memory). Dessen nächtliches Aufräumen steckt in one-memory selbst, dieses Plugin ist dort also nicht nötig. Installieren Sie nur eines von beiden.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `skills/dream/SKILL.md` | Das Vorgehen (prüfen, planen, freigeben, anwenden) |
| `hooks/hooks.json` | Hooks für Sitzungsstart und -ende (automatische Prüfung und Hinweis) |
| `scripts/` | Die Werkzeuge (nur Standardbibliothek): Speicher finden, Prüfung, Sicherung, Anwendung |
| `docs/scheduling.md` | Einrichtung des nächtlichen Laufs |

## Entwicklung

```
python -X utf8 -m unittest discover -s tests -v
```

## Lizenz

MIT ([LICENSE](LICENSE))
