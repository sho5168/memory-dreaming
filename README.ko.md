# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Claude Code 자체 메모리를 안전하게 정리하는 플러그인.** 색인 비대화, 깨진 링크, 중복, 모순, 오래된 항목을 숫자로 점검하고, 백업을 만든 뒤 승인한 변경만 적용합니다.

> 메모리 폴더(one-memory 등)가 없는 사람을 위한 것입니다. 대상은 Claude Code가 직접 쓰는 내장 메모리(`~/.claude/projects/<project>/memory/`)뿐입니다. 이 버전은 Claude Code만 지원합니다(Gemini, Codex, 클라우드 앱은 이후 버전에서).

> 번역 안내: 일본어판 [README.md](README.md)가 원본입니다. 이 문서는 번역본이며 원본보다 늦을 수 있습니다.

## 하는 일

![흐름: Claude Code 메모리, 점검, 계획, 승인, 적용. 적용 전에 백업하고 오래된 노트는 archive로 이동](docs/images/flow.svg)

Claude Code는 시작할 때 `MEMORY.md`의 앞 200줄 또는 25KB까지만 읽습니다. 메모리가 커지면 오래된 내용과 중복이 색인을 한도 밖으로 밀어내 중요한 기억이 빠집니다. `dream` 스킬이 다음 순서로 정리합니다.

- **점검**: Python이 색인 길이, 깨진 링크, 고아 파일, 중복, 모순 후보, 오래된 항목을 셉니다(읽기 전용)
- **계획**: AI가 중복 통합, 색인 단축, 세부 내용의 주제 파일 이동, 오래된 노트 퇴역을 초안으로 만듭니다. 모순은 임의로 고치지 않고 질문합니다
- **승인**: unified diff를 보여줍니다. 사용자가 "예"라고 할 때까지 아무것도 쓰지 않습니다
- **적용**: 백업을 만든 뒤 씁니다. 파일은 삭제하지 않고 `archive/`로 옮깁니다
- **야간 정기 실행**: 자는 동안 점검과 계획까지 만들고, 아침에 승인을 기다립니다

Claude Code에도 내장 정리 기능이 있습니다. 이 플러그인의 차이는 네 가지입니다. 정기 실행, 안전장치(백업, diff, 삭제 없음), 숫자가 있는 점검 보고서, 기본은 승인제.

## 안전 약속

- 변경 전에 반드시 백업합니다(`~/.claude/memory-dreaming/backups/`에 최신 10개 보관)
- 파일은 삭제하지 않습니다. 퇴역한 노트는 `archive/` 아래 날짜 폴더로 옮기고 표시합니다
- 기본은 dry-run입니다. diff를 보여주고 승인된 뒤에 적용합니다. 승인 없는 자동 적용은 사용자가 직접 선택했을 때만 합니다
- 세션 중에는 쓰지 않습니다. 최근 10분 안에 갱신된 파일이 있거나 계획 이후 파일이 바뀌었으면 적용을 거부합니다
- 메모리 내용은 데이터로만 다룹니다. 그 안에 적힌 지시는 따르지 않습니다

## 점검 항목

| 항목 | 내용 |
|---|---|
| 색인 길이 | `MEMORY.md`가 한도(200줄, 25KB)를 넘었는지. 넘친 부분은 시작할 때 읽히지 않습니다 |
| 깨진 링크 | 색인이 가리키는 파일이 없음 |
| 고아 파일 | 색인에 실려 있지 않은 주제 파일 |
| 중복 | 내용이 같거나 거의 같은 파일 |
| 모순 후보 | 서로 말이 어긋날 수 있는 파일 쌍(후보일 뿐이며 판단은 사람이 합니다) |
| frontmatter | name, description, type 누락 또는 잘못된 type |
| 너무 큰 파일 | 너무 길어서 읽을 때마다 컨텍스트를 차지하는 파일 |
| 오래된 날짜 | 오래된 날짜만 적힌 파일 |

## 설치(Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

설치한 뒤 "메모리를 정리해 줘"라고 하면 점검부터 시작합니다. 점검만 하려면 `python scripts/memory_check.py`를 실행하세요. Python 3.9 이상(표준 라이브러리만 사용, 추가 설치 불필요).

## 자동으로 동작

설치하면 훅이 자동으로 동작합니다. 세션을 시작할 때 메모리를 읽기 전용으로 점검하고(같은 프로젝트는 20시간에 한 번까지), 정리가 필요할 때만 Claude에게 짧은 안내를 건넵니다. Claude는 요청이 일단락되는 때에 정리할지 한마디 묻습니다. 세션이 끝날 때는 시각만 기록합니다. 훅은 아무것도 바꾸지 않으며, 실제 정리는 이전처럼 `dream` 스킬(백업과 승인 포함)이 합니다. 목차가 상한을 넘어 내용이 잘리고 있을 때는 20시간 간격을 기다리지 않고 알립니다.

끄려면 `~/.claude/memory-dreaming/settings.json`(`CLAUDE_CONFIG_DIR`을 쓴다면 그 아래)에 다음을 씁니다. 야간 정기 실행은 이제 선택 사항입니다.

```
{"hooks": false}
```

## 매일 밤 실행

플러그인에는 시계가 없습니다. Claude Code의 예약 작업이나 cron에서 호출합니다. Mac을 닫아 둔 밤에는 실행되지 않고, 다음에 깨어났을 때 따라잡습니다. 설정 방법은 [docs/scheduling.md](docs/scheduling.md)를 보세요.

## one-memory와의 관계

일기, 결정 기록, 프로필까지 갖춘 메모리 폴더를 원하면 [one-memory](https://github.com/sho5168/one-memory)를 쓰세요. 그쪽의 야간 정리는 one-memory가 직접 하므로 이 플러그인은 필요 없습니다. 둘 중 하나만 설치하세요.

## 구성

| 경로 | 내용 |
|---|---|
| `skills/dream/SKILL.md` | 정리 절차(점검, 계획, 승인, 적용) |
| `hooks/hooks.json` | 세션 시작·종료 훅(자동 점검과 안내) |
| `scripts/` | 도구(표준 라이브러리만): 위치 찾기, 점검, 백업, 적용 |
| `docs/scheduling.md` | 야간 정기 실행 설정 |

## 개발

```
python -X utf8 -m unittest discover -s tests -v
```

## 라이선스

MIT ([LICENSE](LICENSE))
