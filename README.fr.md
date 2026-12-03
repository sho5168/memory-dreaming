# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Un plugin qui range pendant la nuit le dossier de mémoire créé avec one-memory.** Il rattrape les entrées de journal oubliées, déplace les apprentissages vers le dossier de mémoire, vérifie doublons, fichiers trop volumineux et contradictions, puis reconstruit l'index (rangement nocturne = « dreaming »).

> La compétence `dreaming` de [one-memory](https://github.com/sho5168/one-memory), isolée pour pouvoir être installée seule. Elle n'inclut ni lecture/écriture de mémoire pendant la conversation, ni configuration initiale, ni hooks. C'est un composant limité **au seul rangement nocturne**. (Les instructions elles-mêmes sont rédigées en japonais.)

> Note de traduction : le [README.md](README.md) en japonais fait foi. Ce texte en est une traduction et peut avoir un léger retard.

## Ce qu'il fait

![Déroulement du rangement nocturne : rattraper le journal, déplacer les apprentissages, nettoyer, écrire les notes de vérification, reconstruire l'index et boot.md, rapporter](docs/images/nightly-pass.svg)

En suivant `skills/dreaming/SKILL.md`, l'agent :

1. **Rattrape** les conversations absentes de la section « Journal » du journal personnel, à partir des journaux locaux de conversation (`scripts/diary_backfill.py` ; Claude Code uniquement ; la conversation complète n'est jamais conservée)
2. **Déplace les apprentissages** du journal vers `profile/` et dossiers similaires (les sujets privés ne sont jamais déplacés)
3. **Nettoie** : fusionne les doublons, découpe les fichiers trop volumineux, signale les contradictions, reporte les anciennes lignes du journal des décisions dans des fichiers mensuels, fusionne les copies de conflit de synchronisation et regroupe les registres par appareil (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Il ne supprime jamais de fichier ni de ligne existante ; les contradictions sont notées dans les notes de vérification, pas corrigées
4. **Reconstruit** l'index, `.agent/boot.md` et `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Prérequis

- **Un dossier de mémoire créé avec one-memory** (même structure : `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Ce plugin ne crée pas le dossier ; utilisez pour cela « démarrer la configuration » de one-memory
- Python 3.9 ou supérieur (bibliothèque standard uniquement ; rien à installer)
- L'emplacement du dossier se lit comme dans one-memory : `vault` dans `~/.work-agent/config.json`, ou la variable d'environnement `WORK_AGENT_VAULT`

## Installation (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Ensuite, demandez « `dreaming の手順で夜間の整理をして` » pour le lancer une fois. Des manifestes pour Codex, Cursor et Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) sont aussi fournis, mais les vérifications portent surtout sur Claude Code.

## L'exécuter chaque nuit

Le plugin n'a pas d'horloge. Enregistrez le texte de demande « `dreaming の手順で夜間の整理をして` » dans les tâches planifiées de l'application de bureau, tous les jours à 3:00 (par défaut). **Ne planifiez l'exécution nocturne que sur un seul ordinateur** (ranger depuis plusieurs ordinateurs en même temps crée des conflits de synchronisation). Pour la création, les autorisations et les vérifications, voir [docs/scheduling.md](docs/scheduling.md) (en japonais).

## Relation avec one-memory (imbriquée)

**one-memory inclut la compétence `dreaming` et les scripts de ce plugin** (one-memory = memory-dreaming + le reste), donc les utilisateurs de one-memory n'ont pas besoin de ce plugin. Ceux qui ne veulent que le rangement nocturne installent ce plugin seul. **N'installez qu'un des deux** : avec les deux, deux compétences `dreaming` du même nom apparaissent (dans ce cas, retirez memory-dreaming). Ne créez pas non plus deux planifications nocturnes. Un niveau plus à l'extérieur, **personal-work-agent inclut one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, trois niveaux). N'installez qu'un des trois.

![Relation imbriquée : personal-work-agent contient one-memory, qui contient memory-dreaming (la compétence dreaming et les scripts partagés). Le dépôt intérieur fait foi et est reporté vers l'extérieur avec sync_dreaming.py et sync_one_memory.py. N'installez qu'un des trois](docs/images/nested.svg)

**Ce dépôt fait foi.** La procédure de dreaming et les scripts d'ici se corrigent ici. Pour les reporter dans one-memory, exécutez `python tools/sync_dreaming.py --from <chemin de ce dépôt>` dans une copie de one-memory (ne modifiez pas directement la copie incluse dans one-memory). Ce qu'un plugin extérieur veut ajouter n'entre pas dans les scripts partagés d'ici : il s'ajoute par un petit ensemble fixe de points d'extension (`scripts/memory_extension.py` ; le contrat est dans [docs/extension.md](docs/extension.md)).

## Structure

| Chemin | Contenu |
|---|---|
| `skills/dreaming/SKILL.md` | La procédure du rangement nocturne |
| `skills/dreaming/references/` | Les guides de lecture/écriture (`memory-conventions`) et de format de l'index (`memory-index`). Même contenu que dans one-memory |
| `scripts/` | Outils appelés par la procédure (bibliothèque standard uniquement). La référence est ici (inclus dans one-memory) |
| `templates/`・`examples/sample-vault/` | Modèles minimaux et exemple utilisés par les tests (un dossier de mémoire fictif) |
| `docs/scheduling.md` | Configuration de l'exécution planifiée |

## Développement

```
python -X utf8 -m unittest discover -s tests -v
```

La référence de `skills/dreaming/` et `scripts/` est ce dépôt. Corrigez-les ici, puis exécutez `tools/sync_dreaming.py` dans one-memory pour mettre à jour les copies incluses.

## Licence

MIT ([LICENSE](LICENSE))
