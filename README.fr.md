# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Un plugin qui range en toute sécurité la mémoire propre de Claude Code.** Il contrôle chiffres à l'appui un index trop long, des liens cassés, des doublons, des contradictions et des éléments périmés, fait une sauvegarde, puis n'applique que les changements que vous approuvez.

> Pour ceux qui n'ont pas de dossier de mémoire (comme one-memory). Il ne couvre que la mémoire intégrée que Claude Code écrit lui-même (`~/.claude/projects/<project>/memory/`). Cette version ne gère que Claude Code (Gemini, Codex et les applications cloud viendront dans des versions ultérieures).

> Note de traduction : le [README.md](README.md) en japonais fait foi. Ceci est une traduction qui peut avoir du retard.

## Ce que ça fait

![Flux : mémoire de Claude Code, contrôle, plan, approbation, application. Une sauvegarde est faite avant d'appliquer et les vieilles notes vont dans archive](docs/images/flow.svg)

Au démarrage, Claude Code ne lit que les 200 premières lignes ou 25KB de `MEMORY.md`. Quand la mémoire grossit, les notes périmées et les doublons repoussent l'index au-delà de cette limite et de bons souvenirs sont perdus. La skill `dream` range dans cet ordre.

- **Contrôler** : Python compte la longueur de l'index, les liens cassés, les fichiers orphelins, les doublons, les contradictions possibles et les éléments anciens (lecture seule)
- **Planifier** : l'IA propose de fusionner les doublons, raccourcir l'index, déplacer les détails dans des fichiers de sujet et retirer les vieilles notes. Les contradictions ne sont jamais corrigées seules : elle vous pose la question
- **Approuver** : elle montre un unified diff. Rien n'est écrit tant que vous n'avez pas dit oui
- **Appliquer** : sauvegarde d'abord, puis écrit. Les fichiers ne sont jamais supprimés ; ils vont dans `archive/`
- **Exécution nocturne** : pendant que vous dormez, elle fait le contrôle et le plan, puis attend votre approbation le matin

Claude Code propose aussi une consolidation intégrée de la mémoire. Ce plugin s'en distingue sur quatre points : exécution planifiée, sécurité (sauvegarde, diffs, jamais de suppression), rapport de contrôle chiffré et approbation par défaut.

## Engagements de sécurité

- Une sauvegarde est toujours faite avant tout changement (les 10 plus récentes sont gardées dans `~/.claude/memory-dreaming/backups/`)
- Les fichiers ne sont jamais supprimés. Les notes retirées vont dans un dossier daté sous `archive/` et sont marquées
- Le mode par défaut est dry-run. Vous voyez le diff et il n'est appliqué qu'après approbation. L'application automatique n'a lieu que si vous l'activez vous-même
- Rien n'est écrit pendant une session. L'application est refusée si un fichier a changé dans les 10 dernières minutes ou après la création du plan
- Le contenu de la mémoire est traité comme des données. Les instructions qui s'y trouvent ne sont pas suivies

## Ce qui est contrôlé

| Contrôle | Signification |
|---|---|
| Longueur de l'index | Si `MEMORY.md` dépasse la limite (200 lignes, 25KB). Le surplus n'est pas chargé au démarrage |
| Liens cassés | Une entrée de l'index pointe vers un fichier qui n'existe pas |
| Fichiers orphelins | Fichiers de sujet que l'index ne mentionne pas |
| Doublons | Fichiers au contenu identique ou presque |
| Contradictions possibles | Paires de fichiers qui pourraient se contredire (candidates seulement ; une personne tranche) |
| Frontmatter | name, description ou type manquant, ou type invalide |
| Fichiers trop gros | Fichiers si longs qu'ils consomment du contexte à chaque lecture |
| Dates anciennes | Fichiers qui ne contiennent que de vieilles dates |

## Installation (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Une fois installé, dites « range ma mémoire » et il commence par un contrôle. Pour le contrôle seul, lancez `python scripts/memory_check.py`. Python 3.9 ou supérieur (bibliothèque standard uniquement ; rien d'autre à installer).

## Fonctionnement automatique

Une fois installé, les hooks agissent seuls. Au début de la session, le plugin vérifie la mémoire en lecture seule (au plus une fois toutes les 20 heures par projet) et ne transmet à Claude une courte note que si un rangement est nécessaire. Claude vous demande alors une fois, à un moment naturel de votre demande, si vous souhaitez ranger. À la fin de la session, il enregistre seulement l'heure. Les hooks ne modifient jamais rien : le rangement réel reste fait par le skill `dream`, avec sauvegarde et votre accord. Si l'index dépasse sa limite et que du contenu est perdu, il prévient sans attendre l'intervalle de 20 heures.

Pour le désactiver, écrivez ceci dans `~/.claude/memory-dreaming/settings.json` (sous `CLAUDE_CONFIG_DIR` si vous l'utilisez). L'exécution nocturne est désormais facultative.

```
{"hooks": false}
```

## L'exécuter chaque nuit

Le plugin n'a pas d'horloge propre. Appelez-le depuis une tâche planifiée de Claude Code ou depuis cron. Une nuit où le Mac est fermé est sautée et il rattrape son retard au réveil suivant. Voir [docs/scheduling.md](docs/scheduling.md).

## Lien avec one-memory

Si vous voulez un dossier de mémoire complet (journal, registre des décisions, profil, etc.), utilisez [one-memory](https://github.com/sho5168/one-memory). Son rangement nocturne est intégré à one-memory, donc ce plugin n'y est pas nécessaire. N'installez que l'un des deux.

## Structure

| Chemin | Contenu |
|---|---|
| `skills/dream/SKILL.md` | La procédure (contrôler, planifier, approuver, appliquer) |
| `hooks/hooks.json` | Hooks de début et de fin de session (vérification et note automatiques) |
| `scripts/` | Les outils (bibliothèque standard uniquement) : localisation de la mémoire, contrôle, sauvegarde, application |
| `docs/scheduling.md` | Configuration de l'exécution nocturne |

## Développement

```
python -X utf8 -m unittest discover -s tests -v
```

## Licence

MIT ([LICENSE](LICENSE))
