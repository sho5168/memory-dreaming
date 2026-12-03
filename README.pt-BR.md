# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Um plugin que organiza durante a noite a pasta de memória criada com o one-memory.** Ele recupera as entradas do diário que você esqueceu de escrever, move o que foi aprendido para a pasta de memória, verifica duplicatas, arquivos grandes demais e contradições, e reconstrói o índice (organização noturna = "dreaming").

> A skill `dreaming` do [one-memory](https://github.com/sho5168/one-memory), separada para poder ser instalada sozinha. Ela não tem leitura/escrita de memória durante a conversa, configuração inicial nem hooks. É um componente focado **apenas na organização noturna**. (As instruções em si estão escritas em japonês.)

> Nota de tradução: o [README.md](README.md) em japonês é a versão original. Este texto é uma tradução e pode estar um pouco atrasado.

## O que ele faz

![Fluxo da organização noturna: recuperar o diário, mover o aprendizado, limpar, escrever notas de revisão, reconstruir o índice e o boot.md, relatar](docs/images/nightly-pass.svg)

Seguindo `skills/dreaming/SKILL.md`, o agente:

1. **Recupera** as conversas que faltam na seção "Registro" do diário, a partir dos logs locais de conversa (`scripts/diary_backfill.py`; somente Claude Code; a conversa completa nunca é guardada)
2. **Move o aprendizado** do registro do diário para `profile/` e pastas semelhantes (assuntos privados nunca são movidos)
3. **Limpa**: une duplicatas, divide arquivos grandes demais, sinaliza contradições, passa as linhas antigas do registro de decisões para arquivos mensais, une cópias de conflito de sincronização e junta os livros-razão por dispositivo (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Nunca apaga arquivos nem descarta linhas existentes; as contradições vão para as notas de revisão, não são corrigidas
4. **Reconstrói** o índice, `.agent/boot.md` e `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Requisitos

- **Uma pasta de memória criada com o one-memory** (mesma estrutura: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Este plugin não cria a pasta; para isso use o "iniciar configuração" do one-memory
- Python 3.9 ou superior (somente biblioteca padrão; nada a instalar)
- O local da pasta é lido como no one-memory: `vault` em `~/.work-agent/config.json`, ou a variável de ambiente `WORK_AGENT_VAULT`

## Instalação (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Depois, peça "`dreaming の手順で夜間の整理をして`" para executar uma vez. Manifestos para Codex, Cursor e Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) também estão incluídos, mas a verificação foi feita principalmente no Claude Code.

## Executar toda noite

O plugin não tem relógio. Registre o texto do pedido "`dreaming の手順で夜間の整理をして`" nas tarefas agendadas do aplicativo de desktop, todos os dias às 3:00 (padrão). **Agende a execução noturna em apenas um computador** (organizar em vários ao mesmo tempo gera conflitos de sincronização). Para criar, permissões e verificações, veja [docs/scheduling.md](docs/scheduling.md) (em japonês).

## Relação com o one-memory (aninhada)

**O one-memory inclui a skill `dreaming` e os scripts deste plugin** (one-memory = memory-dreaming + o restante), então quem usa o one-memory não precisa deste plugin. Quem quer apenas a organização noturna instala este plugin sozinho. **Instale somente um dos dois**: com ambos, ficam duas skills `dreaming` com o mesmo nome (nesse caso, remova o memory-dreaming). Também não crie dois agendamentos noturnos. Um nível mais para fora, **o personal-work-agent inclui o one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, três níveis). Instale somente um dos três.

![Relação aninhada: o personal-work-agent contém o one-memory, que contém o memory-dreaming (a skill dreaming e os scripts compartilhados). O repositório interno é a fonte de verdade e é copiado para fora com sync_dreaming.py e sync_one_memory.py. Instale somente um dos três](docs/images/nested.svg)

**Este repositório é a fonte de verdade.** O procedimento do dreaming e os scripts daqui são corrigidos aqui. Para levá-los ao one-memory, execute `python tools/sync_dreaming.py --from <caminho deste repositório>` em uma cópia do one-memory (não edite diretamente a cópia incluída no one-memory). O que um plugin externo quiser acrescentar não entra nos scripts compartilhados daqui: é acrescentado por um pequeno conjunto fixo de pontos de extensão (`scripts/memory_extension.py`; o contrato está em [docs/extension.md](docs/extension.md)).

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `skills/dreaming/SKILL.md` | O procedimento da organização noturna |
| `skills/dreaming/references/` | Os guias de leitura/escrita (`memory-conventions`) e do formato do índice (`memory-index`). Mesmo conteúdo do one-memory |
| `scripts/` | Ferramentas chamadas pelo procedimento (somente biblioteca padrão). A fonte de verdade fica aqui (é incluída no one-memory) |
| `templates/`・`examples/sample-vault/` | Modelos mínimos e exemplo usados pelos testes (uma pasta de memória fictícia) |
| `docs/scheduling.md` | Configuração da execução agendada |

## Desenvolvimento

```
python -X utf8 -m unittest discover -s tests -v
```

A fonte de verdade de `skills/dreaming/` e `scripts/` é este repositório. Corrija aqui e depois execute `tools/sync_dreaming.py` no one-memory para atualizar as cópias incluídas.

## Licença

MIT ([LICENSE](LICENSE))
