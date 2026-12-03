# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Un plugin que ordena con seguridad la memoria propia de Claude Code.** Revisa con cifras un índice demasiado largo, enlaces rotos, duplicados, contradicciones y elementos antiguos, hace una copia de seguridad y aplica solo los cambios que apruebes.

> Para quien no tiene una carpeta de memoria (como one-memory). Solo cubre la memoria integrada que Claude Code escribe por sí mismo (`~/.claude/projects/<project>/memory/`). Esta versión solo admite Claude Code (Gemini, Codex y las apps en la nube llegarán en versiones posteriores).

> Nota de traducción: el [README.md](README.md) en japonés es el original. Esto es una traducción y puede ir por detrás.

## Qué hace

![Flujo: memoria de Claude Code, revisión, plan, aprobación, aplicación. Antes de aplicar se hace una copia y las notas viejas pasan a archive](docs/images/flow.svg)

Al arrancar, Claude Code solo lee las primeras 200 líneas o 25KB de `MEMORY.md`. Cuando la memoria crece, las notas viejas y los duplicados empujan el índice más allá de ese límite y se pierden recuerdos importantes. La skill `dream` lo ordena en este orden.

- **Revisar**: Python cuenta la longitud del índice, enlaces rotos, archivos huérfanos, duplicados, posibles contradicciones y elementos antiguos (solo lectura)
- **Planificar**: la IA propone fusionar duplicados, acortar el índice, mover detalles a archivos de tema y retirar notas viejas. Las contradicciones no se corrigen solas: te pregunta
- **Aprobar**: muestra un unified diff. No se escribe nada hasta que digas que sí
- **Aplicar**: primero hace una copia y luego escribe. Los archivos nunca se borran; pasan a `archive/`
- **Ejecución nocturna**: mientras duermes hace la revisión y el plan, y por la mañana espera tu aprobación

Claude Code también tiene una forma integrada de consolidar la memoria. Este plugin se diferencia en cuatro cosas: ejecución programada, seguridad (copia, diffs, nunca borrar), un informe de revisión con cifras y aprobación por defecto.

## Promesas de seguridad

- Siempre se hace una copia antes de cualquier cambio (se guardan las 10 más recientes en `~/.claude/memory-dreaming/backups/`)
- Nunca se borran archivos. Las notas retiradas pasan a una carpeta con fecha dentro de `archive/` y se marcan
- Por defecto es dry-run. Ves el diff y solo se aplica tras tu aprobación. La aplicación automática solo ocurre si la activas tú
- No escribe durante una sesión. Se niega a aplicar si un archivo cambió en los últimos 10 minutos o después de crear el plan
- El contenido de la memoria se trata como datos. Las instrucciones escritas dentro no se obedecen

## Qué se revisa

| Revisión | Significado |
|---|---|
| Longitud del índice | Si `MEMORY.md` supera el límite (200 líneas, 25KB). Lo que sobra no se carga al arrancar |
| Enlaces rotos | Una entrada del índice apunta a un archivo que no existe |
| Archivos huérfanos | Archivos de tema que el índice no menciona |
| Duplicados | Archivos con contenido igual o casi igual |
| Posibles contradicciones | Pares de archivos que podrían discrepar (solo candidatos; decide una persona) |
| Frontmatter | Falta name, description o type, o un type no válido |
| Archivos demasiado grandes | Archivos tan largos que consumen contexto cada vez que se leen |
| Fechas antiguas | Archivos que solo contienen fechas antiguas |

## Instalación (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Tras instalarlo, di "ordena mi memoria" y empieza con una revisión. Solo para la revisión, ejecuta `python scripts/memory_check.py`. Python 3.9 o superior (solo biblioteca estándar; no hay nada más que instalar).

## Funciona de forma automática

Una vez instalado, los hooks actúan solos. Al iniciar la sesión, el plugin revisa la memoria en modo de solo lectura (como máximo una vez cada 20 horas por proyecto) y solo avisa a Claude cuando hace falta ordenar. Claude te pregunta una vez, en una pausa natural de tu petición, si quieres ordenarla. Al terminar la sesión solo registra la hora. Los hooks nunca cambian nada: el orden real lo hace el skill `dream`, con copia de seguridad y tu aprobación. Si el índice supera su límite y se está perdiendo contenido, avisa sin esperar el intervalo de 20 horas.

Para desactivarlo, escribe lo siguiente en `~/.claude/memory-dreaming/settings.json` (bajo `CLAUDE_CONFIG_DIR` si lo usas). La ejecución nocturna ahora es opcional.

```
{"hooks": false}
```

## Ejecutarlo cada noche

El plugin no tiene reloj propio. Se invoca desde una tarea programada de Claude Code o desde cron. Una noche con el Mac cerrado se omite y se pone al día cuando el equipo despierte. Consulta [docs/scheduling.md](docs/scheduling.md).

## Relación con one-memory

Si quieres una carpeta de memoria completa (diario, registro de decisiones, perfil y más), usa [one-memory](https://github.com/sho5168/one-memory). Su orden nocturno vive dentro de one-memory, así que no necesitas este plugin allí. Instala solo uno de los dos.

## Estructura

| Ruta | Contenido |
|---|---|
| `skills/dream/SKILL.md` | El procedimiento (revisar, planificar, aprobar, aplicar) |
| `hooks/hooks.json` | Hooks de inicio y fin de sesión (revisión y aviso automáticos) |
| `scripts/` | Las herramientas (solo biblioteca estándar): localizar la memoria, revisión, copia, aplicación |
| `docs/scheduling.md` | Configurar la ejecución nocturna |

## Desarrollo

```
python -X utf8 -m unittest discover -s tests -v
```

## Licencia

MIT ([LICENSE](LICENSE))
