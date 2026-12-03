# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**一款在夜间整理 one-memory 记忆文件夹的插件。** 它会补回漏写的日记，把学到的内容移入记忆文件夹，检查重复、过大和矛盾之处，并重建目录和索引（夜间整理＝dreaming）。

> 从 [one-memory](https://github.com/sho5168/one-memory) 中单独拆出 `dreaming` 技能，使其可以独立安装。它不包含对话中的记忆读写、首次设置和钩子，是只专注于**夜间整理**的组件。（说明书本身是用日语写的。）

> 翻译说明：日语版 [README.md](README.md) 是正本。本文是它的翻译，更新可能稍有滞后。

## 它做什么

![夜间整理的流程：补回日记、移动学到的内容、清理、写确认备忘、重建目录与 boot.md、报告](docs/images/nightly-pass.svg)

代理按照 `skills/dreaming/SKILL.md` 的步骤，执行以下操作：

1. **补回**：从本地对话日志中找出日记「日志」栏里缺少的对话并补上（`scripts/diary_backfill.py`；仅限 Claude Code；不保存对话全文）
2. **移动所学**：把日记日志中的内容移到 `profile/` 等文件夹（私人事项不移动）
3. **清理**：合并重复、拆分过大的文件、标出矛盾、把旧的决定日志行按月归档、合并同步冲突副本、合并各设备的台账（`vault_check.py`、`decisions_rollover.py`、`conflict_merge.py`、`ledger_fold.py`）。不删除文件，也不丢弃已有的行；矛盾只写入确认备忘，不擅自修改
4. **重建**目录、`.agent/boot.md` 和 `.agent/build/`（`memory_boot.py`、`memory_compile.py`）

## 前提条件

- **由 one-memory 创建的记忆文件夹**（结构相同：`settings.md`、`decisions.md`、`diary/`、`review-notes.md` 等）。本插件不会创建记忆文件夹；请用 one-memory 的「开始设置」来创建
- Python 3.9 及以上（仅用标准库，无需额外安装）
- 记忆文件夹的位置与 one-memory 一样读取：`~/.work-agent/config.json` 中的 `vault`（也可用环境变量 `WORK_AGENT_VAULT`）

## 安装（Claude Code）

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

安装后，请说「`dreaming の手順で夜間の整理をして`」，即可当场运行一次。也附带了 Codex、Cursor、Antigravity 的清单文件（`.codex-plugin/`、`.cursor-plugin/`、`.antigravity-plugin/`、`.agents/plugins/`），但主要以 Claude Code 验证过。

## 每晚运行

插件本身没有时钟。请在桌面应用的定时任务中，把请求文本「`dreaming の手順で夜間の整理をして`」登记为每天 3:00（默认）运行。**夜间定时任务只在一台电脑上设置**（多台电脑同时整理会产生同步冲突）。创建方法、权限和确认方式见 [docs/scheduling.md](docs/scheduling.md)（日语）。

## 与 one-memory 的关系（嵌套）

**one-memory 内置了本插件的 `dreaming` 技能和脚本**（one-memory ＝ memory-dreaming ＋ 其他部分）。使用 one-memory 的人无需安装本插件；只想要夜间整理的人，可以单独安装本插件。**两者只装其一**（两个都装，会出现两个同名的 `dreaming` 技能，此时请卸载 memory-dreaming）。夜间定时任务也不要重复创建。 再往外一层，**personal-work-agent 内置了 one-memory**（personal-work-agent ⊃ one-memory ⊃ memory-dreaming，三层嵌套）。三者只装其一。

![嵌套关系：personal-work-agent 包含 one-memory，one-memory 又包含 memory-dreaming（dreaming 技能和共用脚本）。正本在内层仓库，通过 sync_dreaming.py 和 sync_one_memory.py 向外同步。三者只装其一](docs/images/nested.svg)

**本仓库是正本。** dreaming 的说明书和这里的脚本都在这里修改。要同步到 one-memory，请在 one-memory 的检出目录中执行 `python tools/sync_dreaming.py --from <本仓库的路径>`（不要直接在 one-memory 里修改）。 外层插件想增加的功能，不放进本仓库的共用脚本，而是通过固定的少量扩展点（`scripts/memory_extension.py`，约定见 [docs/extension.md](docs/extension.md)）添加。

## 结构

| 路径 | 内容 |
|---|---|
| `skills/dreaming/SKILL.md` | 夜间整理的说明书 |
| `skills/dreaming/references/` | 读写规范（`memory-conventions`）和目录格式（`memory-index`）。内容与 one-memory 的说明书相同 |
| `scripts/` | 说明书调用的工具（仅标准库）。正本在这里（会内置到 one-memory） |
| `templates/`・`examples/sample-vault/` | 测试使用的最小模板和示例（虚构的记忆文件夹） |
| `docs/scheduling.md` | 定时运行的设置 |

## 开发

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/` 和 `scripts/` 的正本在本仓库。先在这里修改，再到 one-memory 执行 `tools/sync_dreaming.py` 更新内置部分。

## 许可证

MIT ([LICENSE](LICENSE))
