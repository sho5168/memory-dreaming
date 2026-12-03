# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**one-memory로 만든 기억 폴더를 밤사이에 정리하는 플러그인.** 빠뜨린 일기를 다시 채우고, 배운 내용을 기억 폴더로 옮기고, 중복·비대화·모순을 점검한 뒤 목차와 색인을 다시 만듭니다(야간 정리＝드리밍).

> [one-memory](https://github.com/sho5168/one-memory)의 `dreaming` 스킬만 떼어 내어 단독으로 설치할 수 있게 한 것입니다. 대화 중 기억 읽기·쓰기, 최초 설정, 훅은 없습니다. **야간 정리만** 담당하는 부품입니다. (절차서 자체는 일본어로 쓰여 있습니다.)

> 번역 안내: 일본어판 [README.md](README.md)가 원본입니다. 이 문서는 번역본이며 갱신이 다소 늦을 수 있습니다.

## 무엇을 하는가

![야간 정리의 흐름: 일기 보충, 배운 내용 이동, 청소, 확인 메모 작성, 목차와 boot.md 재생성, 보고](docs/images/nightly-pass.svg)

에이전트는 `skills/dreaming/SKILL.md`의 절차에 따라 다음을 수행합니다.

1. **다시 채우기**: 일기의 「로그」 항목에 없는 대화를 로컬 대화 로그에서 찾아 보충합니다(`scripts/diary_backfill.py`, Claude Code 전용, 대화 전문은 저장하지 않음)
2. **배운 내용 옮기기**: 일기 로그에서 `profile/` 등으로 옮깁니다(사적인 내용은 옮기지 않음)
3. **청소**: 중복 통합, 비대한 파일 분할, 모순 검출, 오래된 결정 로그 행의 월별 이관, 동기화 충돌 사본 통합, 기기별 장부 합치기(`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). 파일을 삭제하지 않고 기존 행도 버리지 않으며, 모순은 고치지 않고 확인 메모에 적습니다
4. 목차, `.agent/boot.md`, `.agent/build/`를 **다시 만들기**(`memory_boot.py`, `memory_compile.py`)

## 전제 조건

- **one-memory로 만든 기억 폴더**(같은 구성: `settings.md`, `decisions.md`, `diary/`, `review-notes.md` 등). 이 플러그인은 기억 폴더를 만들지 않습니다. 만들려면 one-memory의 「설정 시작」을 사용하세요
- Python 3.9 이상(표준 라이브러리만 사용, 추가 설치 불필요)
- 기억 폴더의 위치는 one-memory와 같이 `~/.work-agent/config.json`의 `vault`에서 읽습니다(환경 변수 `WORK_AGENT_VAULT`도 가능)

## 설치(Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

설치한 뒤 「`dreaming の手順で夜間の整理をして`」라고 요청하면 그 자리에서 한 번 실행됩니다. Codex·Cursor·Antigravity용 매니페스트(`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`)도 들어 있지만, 동작 확인은 주로 Claude Code에서 했습니다.

## 매일 밤 실행하기

플러그인에는 시계가 없습니다. 데스크톱 앱의 정기 실행에 요청문 「`dreaming の手順で夜間の整理をして`」를 매일 3:00(기본값)으로 등록하세요. **야간 정기 실행은 한 대의 PC에만 설정합니다**(여러 PC가 동시에 정리하면 동기화 충돌이 생김). 만드는 방법·권한·확인 방법은 [docs/scheduling.md](docs/scheduling.md)(일본어)를 참고하세요.

## one-memory와의 관계(중첩)

**one-memory는 이 플러그인의 `dreaming` 스킬과 스크립트를 포함하고 있습니다**(one-memory ＝ memory-dreaming ＋ 그 외). one-memory를 쓰는 사람은 이 플러그인을 설치할 필요가 없습니다. 야간 정리만 필요한 사람이 이 플러그인을 단독으로 설치합니다. **둘 중 하나만 설치하세요**(둘 다 설치하면 같은 이름의 `dreaming` 스킬이 둘 생깁니다. 그 경우 memory-dreaming을 제거하세요). 야간 정기 실행도 중복해서 만들지 마세요. 한 단계 더 바깥에서는 **personal-work-agent가 one-memory를 포함하고 있습니다**(personal-work-agent ⊃ one-memory ⊃ memory-dreaming, 3단 중첩). 셋 중 하나만 설치하세요.

![중첩 관계: personal-work-agent가 one-memory를, one-memory가 memory-dreaming(dreaming 스킬과 공용 스크립트)을 포함. 원본은 안쪽 저장소이며 sync_dreaming.py와 sync_one_memory.py로 바깥쪽에 복사. 셋 중 하나만 설치](docs/images/nested.svg)

**이 저장소가 원본입니다.** dreaming 절차서와 여기 있는 스크립트는 여기서 고칩니다. one-memory로는 one-memory 체크아웃에서 `python tools/sync_dreaming.py --from <이 저장소의 경로>`를 실행해 복사합니다(one-memory 쪽에서 직접 고치지 않음). 바깥쪽 플러그인이 더하고 싶은 기능은 이 저장소의 공용 스크립트에 넣지 않고, 정해진 작은 확장 지점(`scripts/memory_extension.py`, 규약은 [docs/extension.md](docs/extension.md))으로 추가합니다.

## 구성

| 경로 | 내용 |
|---|---|
| `skills/dreaming/SKILL.md` | 야간 정리 절차서 |
| `skills/dreaming/references/` | 읽기·쓰기 규칙(`memory-conventions`)과 목차 형식(`memory-index`). one-memory의 절차서와 같은 내용 |
| `scripts/` | 절차서가 호출하는 도구(표준 라이브러리만). 원본은 여기(one-memory에 포함됨) |
| `templates/`・`examples/sample-vault/` | 테스트가 쓰는 최소 템플릿과 견본(가상의 기억 폴더) |
| `docs/scheduling.md` | 정기 실행 설정 |

## 개발

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/`과 `scripts/`의 원본은 이 저장소입니다. 여기서 고친 뒤 one-memory에서 `tools/sync_dreaming.py`를 실행해 포함된 사본을 갱신하세요.

## 라이선스

MIT ([LICENSE](LICENSE))
