# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Um plugin que organiza com segurança a memória própria do Claude Code.** Verifica com números um índice grande demais, links quebrados, duplicatas, contradições e itens antigos, faz um backup e aplica só as mudanças que você aprovar.

> Para quem não tem uma pasta de memória (como o one-memory). Cobre apenas a memória embutida que o próprio Claude Code escreve (`~/.claude/projects/<project>/memory/`). Esta versão só oferece suporte ao Claude Code (Gemini, Codex e os apps na nuvem ficam para versões futuras).

> Nota de tradução: o [README.md](README.md) em japonês é o original. Esta é uma tradução e pode estar atrasada.

## O que faz

![Fluxo: memória do Claude Code, verificação, plano, aprovação, aplicação. Um backup é feito antes de aplicar e notas antigas vão para archive](docs/images/flow.svg)

Ao iniciar, o Claude Code lê apenas as primeiras 200 linhas ou 25KB do `MEMORY.md`. Quando a memória cresce, notas antigas e duplicatas empurram o índice para além desse limite e boas lembranças são perdidas. A skill `dream` organiza nesta ordem.

- **Verificar**: o Python conta o tamanho do índice, links quebrados, arquivos órfãos, duplicatas, candidatas a contradição e itens antigos (somente leitura)
- **Planejar**: a IA propõe unir duplicatas, encurtar o índice, mover detalhes para arquivos de tópico e aposentar notas antigas. Contradições não são corrigidas sozinhas: ela pergunta a você
- **Aprovar**: mostra um unified diff. Nada é escrito até você dizer sim
- **Aplicar**: faz um backup primeiro e depois escreve. Arquivos nunca são apagados; vão para `archive/`
- **Execução noturna**: enquanto você dorme, faz a verificação e o plano, e de manhã espera a sua aprovação

O Claude Code também tem uma forma embutida de consolidar a memória. Este plugin se diferencia em quatro pontos: execução agendada, segurança (backup, diffs, nunca apagar), um relatório de verificação com números e aprovação por padrão.

## Promessas de segurança

- Sempre é feito um backup antes de qualquer mudança (os 10 mais recentes ficam em `~/.claude/memory-dreaming/backups/`)
- Arquivos nunca são apagados. Notas aposentadas vão para uma pasta com data dentro de `archive/` e são marcadas
- O padrão é dry-run. Você vê o diff e só se aplica depois da aprovação. A aplicação automática só acontece se você ativar
- Não escreve durante uma sessão. Recusa aplicar se um arquivo mudou nos últimos 10 minutos ou depois da criação do plano
- O conteúdo da memória é tratado como dado. Instruções escritas nele não são seguidas

## O que é verificado

| Verificação | Significado |
|---|---|
| Tamanho do índice | Se o `MEMORY.md` passa do limite (200 linhas, 25KB). O excesso não é carregado ao iniciar |
| Links quebrados | Uma entrada do índice aponta para um arquivo que não existe |
| Arquivos órfãos | Arquivos de tópico que o índice não lista |
| Duplicatas | Arquivos com conteúdo igual ou quase igual |
| Candidatas a contradição | Pares de arquivos que podem discordar (apenas candidatas; uma pessoa decide) |
| Frontmatter | Falta de name, description ou type, ou type inválido |
| Arquivos grandes demais | Arquivos tão longos que consomem contexto a cada leitura |
| Datas antigas | Arquivos que só contêm datas antigas |

## Instalação (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Depois de instalar, diga "organize minha memória" e ele começa pela verificação. Só para a verificação, rode `python scripts/memory_check.py`. Python 3.9 ou superior (apenas biblioteca padrão; nada mais a instalar).

## Funciona automaticamente

Depois de instalado, os hooks atuam sozinhos. No início da sessão, o plugin verifica a memória somente para leitura (no máximo uma vez a cada 20 horas por projeto) e só avisa o Claude quando é preciso arrumar. O Claude pergunta uma vez, numa pausa natural do seu pedido, se você quer arrumar. No fim da sessão, apenas registra o horário. Os hooks nunca alteram nada: a arrumação de verdade continua com o skill `dream`, com backup e a sua aprovação. Se o índice passou do limite e conteúdo está sendo perdido, avisa sem esperar o intervalo de 20 horas.

Para desligar, escreva o seguinte em `~/.claude/memory-dreaming/settings.json` (dentro de `CLAUDE_CONFIG_DIR`, se você o usa). A execução noturna agora é opcional.

```
{"hooks": false}
```

## Executar toda noite

O plugin não tem relógio próprio. Chame-o de uma tarefa agendada do Claude Code ou do cron. Uma noite com o Mac fechado é pulada e ele se atualiza quando a máquina acordar. Veja [docs/scheduling.md](docs/scheduling.md).

## Relação com o one-memory

Se você quer uma pasta de memória completa (diário, registro de decisões, perfil e mais), use o [one-memory](https://github.com/sho5168/one-memory). A organização noturna dele fica dentro do próprio one-memory, então você não precisa deste plugin lá. Instale apenas um dos dois.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `skills/dream/SKILL.md` | O procedimento (verificar, planejar, aprovar, aplicar) |
| `hooks/hooks.json` | Hooks de início e fim de sessão (verificação e aviso automáticos) |
| `scripts/` | As ferramentas (somente biblioteca padrão): localizar a memória, verificação, backup, aplicação |
| `docs/scheduling.md` | Configuração da execução noturna |

## Desenvolvimento

```
python -X utf8 -m unittest discover -s tests -v
```

## Licença

MIT ([LICENSE](LICENSE))
