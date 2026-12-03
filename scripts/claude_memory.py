"""Claude Code 自身の組み込みメモリ（auto memory）の場所と中身を読む（標準ライブラリだけ・読み取り専用）。

- 設定フォルダ: 環境変数 CLAUDE_CONFIG_DIR、無ければ ~/.claude
- メモリの場所: <設定フォルダ>/projects/<project>/memory/。settings.json の autoMemoryDirectory があればそれ
- 目次: MEMORY.md（1行1件、トピックファイルへのリンク）。トピックファイルは Markdown（先頭に YAML の frontmatter があってもよい）
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

INDEX_NAME = 'MEMORY.md'
ARCHIVE_DIR = 'archive'
INDEX_MAX_LINES = 200
INDEX_MAX_BYTES = 25 * 1024
VALID_TYPES = ('user', 'feedback', 'project', 'reference')
RECENT_MINUTES = 10

_ENTRY = re.compile(r'^\s*[-*+]\s*\[([^\]]*)\]\(([^)\s]+)\)\s*(.*)$')


def config_dir():
    env = os.environ.get('CLAUDE_CONFIG_DIR')
    if env:
        return Path(os.path.expanduser(env))
    return Path(os.path.expanduser('~')) / '.claude'


def read_settings(path):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def auto_memory_override():
    """settings.json の autoMemoryDirectory（無ければ None）。"""
    value = read_settings(config_dir() / 'settings.json').get('autoMemoryDirectory')
    if isinstance(value, str) and value.strip():
        return Path(os.path.expanduser(value.strip()))
    return None


def user_claude_md():
    return config_dir() / 'CLAUDE.md'


def dream_settings_path():
    return config_dir() / 'memory-dreaming' / 'settings.json'


def dream_mode():
    """'propose'（既定。承認してから適用）か 'auto'（利用者が自分で選んだときだけ）。"""
    mode = read_settings(dream_settings_path()).get('mode')
    return 'auto' if mode == 'auto' else 'propose'


def projects():
    """[{'name', 'memory_dir'}]。autoMemoryDirectory があれば、それ1つだけ。"""
    override = auto_memory_override()
    if override is not None:
        return [{'name': 'custom', 'memory_dir': override}] if override.is_dir() else []
    root = config_dir() / 'projects'
    found = []
    if root.is_dir():
        for p in sorted(root.iterdir()):
            memory = p / 'memory'
            if memory.is_dir():
                found.append({'name': p.name, 'memory_dir': memory})
    return found


def resolve_project(name):
    for p in projects():
        if p['name'] == name:
            return p
    return None


def parse_frontmatter(text):
    """(frontmatter の辞書 or None, 本文)。単純な「key: value」だけを読む。"""
    text = text.lstrip('﻿')
    m = re.match(r'---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)', text, re.S)
    if not m:
        return None, text
    data = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(':')
        if sep and k.strip() and not k.startswith((' ', '\t')):
            data[k.strip()] = v.strip().strip('\'"')
    return data, text[m.end():]


def parse_index(text):
    """MEMORY.md の項目: [{'line', 'title', 'target', 'note'}]（line は1始まり）。"""
    entries = []
    for i, line in enumerate(text.splitlines(), 1):
        m = _ENTRY.match(line)
        if m:
            entries.append({'line': i, 'title': m.group(1), 'target': m.group(2), 'note': m.group(3)})
    return entries


def is_external(target):
    return bool(re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target)) or target.startswith('#')


def normalize_target(target):
    """目次のリンク先を、メモリフォルダからの相対パス（/ 区切り）にする。"""
    target = target.split('#', 1)[0].strip()
    if target.startswith('./'):
        target = target[2:]
    return target.replace('\\', '/')


def topic_files(memory_dir):
    """MEMORY.md と archive/ を除く *.md。{相対パス: 情報}。"""
    memory_dir = Path(memory_dir)
    files = {}
    for path in sorted(memory_dir.rglob('*.md')):
        rel = path.relative_to(memory_dir).as_posix()
        if rel == INDEX_NAME or rel.split('/')[0] == ARCHIVE_DIR:
            continue
        try:
            raw = path.read_bytes()
            text = raw.decode('utf-8', 'replace')
            st = path.stat()
        except OSError:
            continue
        front, body = parse_frontmatter(text)
        files[rel] = {'path': rel, 'size': len(raw), 'lines': len(text.splitlines()),
                      'mtime': st.st_mtime, 'frontmatter': front, 'body': body}
    return files


def recently_modified(paths, minutes=RECENT_MINUTES, now=None):
    now = time.time() if now is None else now
    out = []
    for p in paths:
        try:
            if now - Path(p).stat().st_mtime < minutes * 60:
                out.append(str(p))
        except OSError:
            pass
    return out


def all_files(memory_dir):
    return [p for p in Path(memory_dir).rglob('*') if p.is_file()]


def main(argv=None):
    ap = argparse.ArgumentParser(description='Claude Code のメモリの場所を表示する')
    ap.add_argument('what', nargs='?', default='list', choices=['list', 'mode'])
    args = ap.parse_args(argv)
    if args.what == 'mode':
        print(dream_mode())
        return 0
    for p in projects():
        print('%s\t%s' % (p['name'], p['memory_dir']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
