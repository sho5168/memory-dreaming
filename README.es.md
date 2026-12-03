# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Un plugin que ordena durante la noche la carpeta de memoria creada con one-memory.** Recupera las entradas del diario que olvidaste escribir, traslada lo aprendido a la carpeta de memoria, revisa duplicados, archivos demasiado grandes y contradicciones, y reconstruye el índice (ordenado nocturno = «dreaming»).

> La habilidad `dreaming` de [one-memory](https://github.com/sho5168/one-memory), separada para poder instalarla por sí sola. No incluye lectura/escritura de memoria durante la conversación, configuración inicial ni hooks. Es un componente centrado **solo en el ordenado nocturno**. (Las instrucciones están escritas en japonés.)

> Nota de traducción: el [README.md](README.md) en japonés es la versión original. Este texto es una traducción y puede ir algo por detrás.

## Qué hace

![Flujo del ordenado nocturno: recuperar el diario, trasladar lo aprendido, limpiar, escribir notas de revisión, reconstruir el índice y boot.md, informar](docs/images/nightly-pass.svg)

Siguiendo `skills/dreaming/SKILL.md`, el agente:

1. **Recupera** las conversaciones que faltan en el apartado «Registro» del diario, a partir de los registros locales de conversación (`scripts/diary_backfill.py`; solo Claude Code; nunca se guarda la conversación completa)
2. **Traslada lo aprendido** del registro del diario a `profile/` y carpetas similares (los asuntos privados nunca se trasladan)
3. **Limpia**: fusiona duplicados, divide archivos demasiado grandes, señala contradicciones, pasa las líneas antiguas del registro de decisiones a archivos mensuales, fusiona copias de conflictos de sincronización y une los libros por dispositivo (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Nunca borra archivos ni descarta líneas existentes; las contradicciones se anotan en las notas de revisión, no se corrigen
4. **Reconstruye** el índice, `.agent/boot.md` y `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Requisitos

- **Una carpeta de memoria creada con one-memory** (misma estructura: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Este plugin no crea la carpeta; para eso usa «Empezar la configuración» de one-memory
- Python 3.9 o superior (solo biblioteca estándar; no hay que instalar nada)
- La ubicación de la carpeta se lee igual que en one-memory: `vault` en `~/.work-agent/config.json`, o la variable de entorno `WORK_AGENT_VAULT`

## Instalación (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Después, pide «`dreaming の手順で夜間の整理をして`» para ejecutarlo una vez. Se incluyen también manifiestos para Codex, Cursor y Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`), pero la verificación se ha hecho sobre todo con Claude Code.

## Ejecutarlo cada noche

El plugin no tiene reloj. Registra el texto de la petición «`dreaming の手順で夜間の整理をして`» en las tareas programadas de la aplicación de escritorio, cada día a las 3:00 (valor por defecto). **Programa la ejecución nocturna en un solo equipo** (ordenar desde varios equipos a la vez genera conflictos de sincronización). Para crearla, los permisos y las comprobaciones, consulta [docs/scheduling.md](docs/scheduling.md) (en japonés).

## Relación con one-memory (anidada)

**one-memory incluye la habilidad `dreaming` y los scripts de este plugin** (one-memory = memory-dreaming + el resto), así que quien use one-memory no necesita este plugin. Quien solo quiera el ordenado nocturno puede instalar este plugin por separado. **Instala solo uno de los dos**: con ambos aparecen dos habilidades `dreaming` con el mismo nombre (en ese caso, quita memory-dreaming). Tampoco crees dos programaciones nocturnas. Un nivel más afuera, **personal-work-agent incluye one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, tres niveles). Instala solo uno de los tres.

![Relación anidada: personal-work-agent contiene one-memory, que contiene memory-dreaming (la habilidad dreaming y los scripts compartidos). El repositorio interior es la fuente de verdad y se copia hacia fuera con sync_dreaming.py y sync_one_memory.py. Instala solo uno de los tres](docs/images/nested.svg)

**Este repositorio es la fuente de verdad.** El procedimiento de dreaming y los scripts de aquí se corrigen aquí. Para pasarlos a one-memory, ejecuta `python tools/sync_dreaming.py --from <ruta de este repositorio>` en una copia de one-memory (no edites directamente la copia incluida en one-memory). Lo que un plugin exterior quiera añadir no entra en los scripts compartidos de aquí: se añade mediante un pequeño conjunto fijo de puntos de extensión (`scripts/memory_extension.py`; el contrato está en [docs/extension.md](docs/extension.md)).

## Estructura

| Ruta | Contenido |
|---|---|
| `skills/dreaming/SKILL.md` | El procedimiento del ordenado nocturno |
| `skills/dreaming/references/` | Las guías de lectura/escritura (`memory-conventions`) y del formato del índice (`memory-index`). Mismo contenido que en one-memory |
| `scripts/` | Herramientas que llama el procedimiento (solo biblioteca estándar). La fuente de verdad está aquí (se incluyen en one-memory) |
| `templates/`・`examples/sample-vault/` | Plantillas mínimas y ejemplo que usan las pruebas (una carpeta de memoria ficticia) |
| `docs/scheduling.md` | Configuración de la ejecución programada |

## Desarrollo

```
python -X utf8 -m unittest discover -s tests -v
```

La fuente de verdad de `skills/dreaming/` y `scripts/` es este repositorio. Corrígelos aquí y luego ejecuta `tools/sync_dreaming.py` en one-memory para actualizar las copias incluidas.

## Licencia

MIT ([LICENSE](LICENSE))
