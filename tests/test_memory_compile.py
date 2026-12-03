"""memory_compile.py（AI 用の索引と要約を .agent/build/ に作る）の確認（標準ライブラリだけ）。"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'examples' / 'sample-vault'
sys.path.insert(0, str(ROOT / 'scripts'))

import memory_boot  # noqa: E402
import memory_compile  # noqa: E402

TODAY = date(2026, 11, 28)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode('utf-8'))


class Compile(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.vault = Path(self.folder.name) / 'vault'
        shutil.copytree(str(SAMPLE), str(self.vault))

    def index(self):
        return json.loads((self.vault / '.agent' / 'build' / 'index.json').read_text(encoding='utf-8'))

    def build(self):
        result = memory_compile.compile_vault(self.vault, TODAY)
        self.assertTrue(result['ok'], result)
        return result

    def test_collects_decisions_theme_and_diary_lines(self):
        self.build()
        index = self.index()
        by_file = {}
        for atom in index['atoms']:
            by_file.setdefault(atom['file'], []).append(atom)
        self.assertEqual(len(by_file['decisions.md']), 8)
        self.assertEqual(by_file['decisions.md'][0]['date'], '2026-11-26')
        self.assertTrue(any('12時台に会議を入れない' in a['text'] for a in by_file['profile/preferences.md']))
        self.assertTrue(any(f.startswith('diary/2026-11-27') for f in by_file))
        diary = by_file['diary/2026-11-27.md'][0]
        self.assertEqual(diary['date'], '2026-11-27')
        self.assertEqual(len(diary['id']), 6)
        self.assertLessEqual(len(diary['text']), 160)
        self.assertEqual(index['version'], memory_compile.VERSION)
        self.assertEqual(len(index['lens']), len(index['atoms']))

    def test_table_header_rows_readmes_archive_and_dot_folders_are_skipped(self):
        write(self.vault / 'work' / 'table.md', '# 表\n\n| 項目 | 説明 |\n|---|---|\n| 見積の流れ | 先に範囲を決める |\n')
        write(self.vault / 'archive' / 'old.md', '- アーカイブの古い行はここにあるだけ\n')
        write(self.vault / '.agent' / 'x.md', '- 隠しフォルダの行は集めない\n')
        self.build()
        texts = [a['text'] for a in self.index()['atoms']]
        files = {a['file'] for a in self.index()['atoms']}
        self.assertIn('見積の流れ=先に範囲を決める', texts)
        self.assertNotIn('項目=説明', texts)
        self.assertFalse(any(f.startswith(('archive/', '.agent/')) for f in files))
        self.assertFalse(any(f.endswith('README.md') for f in files))

    def test_old_diary_lines_are_left_out(self):
        write(self.vault / 'diary' / '2026-09-01.md', '# 2026-09-01\n\n## ログ\n\n- 09:00〜09:10（開発）古い日記の行は索引に入れない\n')
        self.build()
        self.assertFalse(any(a['file'] == 'diary/2026-09-01.md' for a in self.index()['atoms']))

    def test_banned_word_lines_are_excluded(self):
        settings = self.vault / 'settings.md'
        text = settings.read_text(encoding='utf-8')
        self.assertNotIn('禁止語：', text)
        settings.write_text(text + '\n## 機密の扱い（confidentiality）\n\n- 禁止語：決裁, 山田\n', encoding='utf-8')
        self.build()
        texts = ' '.join(a['text'] for a in self.index()['atoms'])
        self.assertNotIn('決裁', texts)
        self.assertNotIn('山田', texts)
        digest = (self.vault / '.agent' / 'build' / 'digest.md').read_text(encoding='utf-8')
        self.assertNotIn('山田', digest)

    def test_unchanged_rebuild_does_not_rewrite(self):
        first = self.build()
        self.assertTrue(first['index_written'] and first['digest_written'])
        build = self.vault / '.agent' / 'build'
        before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in build.iterdir()}
        second = self.build()
        self.assertFalse(second['index_written'] or second['digest_written'])
        after = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in build.iterdir()}
        self.assertEqual(before, after)
        write(self.vault / 'work' / 'learnings.md', (self.vault / 'work' / 'learnings.md').read_text(encoding='utf-8') + '- 新しい学びの行を足した\n')
        third = self.build()
        self.assertTrue(third['index_written'])

    def test_only_build_folder_is_written(self):
        before = {p.relative_to(self.vault).as_posix(): p.read_bytes() for p in self.vault.rglob('*') if p.is_file()}
        self.build()
        after = {p.relative_to(self.vault).as_posix(): p.read_bytes() for p in self.vault.rglob('*') if p.is_file()}
        for name, data in before.items():
            self.assertEqual(after[name], data, name)
        extra = set(after) - set(before)
        self.assertTrue(all(n.startswith('.agent/') for n in extra), extra)
        self.assertIn('.agent/build/index.json', extra)

    def test_digest_lists_files_and_is_capped(self):
        self.build()
        digest = (self.vault / '.agent' / 'build' / 'digest.md').read_text(encoding='utf-8')
        self.assertIn('profile/preferences.md', digest)
        self.assertIn('work/learnings.md', digest)
        self.assertLessEqual(len(digest), memory_compile.DIGEST_CAP + 100)
        for number in range(60):
            write(self.vault / 'work' / ('topic%02d.md' % number), '# テーマ%02d\n\n- 最初の行の内容がここに入る%02d\n- 二つ目の行\n' % (number, number))
        self.build()
        digest = (self.vault / '.agent' / 'build' / 'digest.md').read_text(encoding='utf-8')
        self.assertLessEqual(len(digest), memory_compile.DIGEST_CAP + 100)
        self.assertIn('ほか', digest)

    def test_terms(self):
        terms = memory_compile.terms_of('12時台に会議を入れない Python3 の API')
        self.assertIn('会議', terms)
        self.assertIn('python3', terms)
        self.assertIn('api', terms)
        self.assertNotIn('ない', terms)  # ひらがなだけの2文字は除く

    def test_never_raises_and_cli_exits_zero(self):
        self.assertFalse(memory_compile.compile_vault(self.vault / 'missing')['ok'])
        self.assertEqual(memory_compile.main(['--vault', str(self.vault / 'missing')]), 0)
        self.assertEqual(memory_compile.main(['--vault', str(self.vault)]), 0)


class Incremental(unittest.TestCase):
    """cache.json（変わっていないファイルを開かない）と、行数の上限での優先順位。"""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.vault = Path(self.folder.name) / 'vault'
        shutil.copytree(str(SAMPLE), str(self.vault))
        self.build_dir = self.vault / '.agent' / 'build'

    def build(self):
        result = memory_compile.compile_vault(self.vault, TODAY)
        self.assertTrue(result['ok'], result)
        return result

    def index(self):
        data = json.loads((self.build_dir / 'index.json').read_text(encoding='utf-8'))
        data.pop('generated')
        return data

    def reads(self):
        """build() の間に開いたファイルの相対パス。"""
        opened = []
        original = memory_boot.read_text

        def counting(path, *args, **kwargs):
            opened.append(Path(path).relative_to(self.vault).as_posix())
            return original(path, *args, **kwargs)
        memory_boot.read_text = counting
        try:
            self.build()
        finally:
            memory_boot.read_text = original
        return opened

    def fresh_index(self):
        """キャッシュを消して作り直した索引（キャッシュありの結果と比べる基準）。"""
        (self.build_dir / 'cache.json').unlink()
        self.build()
        return self.index()

    def test_unchanged_rerun_opens_no_source_files(self):
        self.build()
        self.assertTrue((self.build_dir / 'cache.json').is_file())
        before = self.index()
        cache_before = (self.build_dir / 'cache.json').read_bytes()
        self.assertEqual(self.reads(), [])
        self.assertEqual(self.index(), before)
        self.assertEqual((self.build_dir / 'cache.json').read_bytes(), cache_before)

    def test_modified_file_is_the_only_one_read(self):
        self.build()
        path = self.vault / 'work' / 'learnings.md'
        write(path, path.read_text(encoding='utf-8') + '- キャッシュの確認のための新しい行\n')
        self.assertEqual(self.reads(), ['work/learnings.md'])
        index = self.index()
        self.assertTrue(any('キャッシュの確認のための新しい行' in a['text'] for a in index['atoms']))
        self.assertEqual(index, self.fresh_index())

    def test_deleted_file_disappears_from_index_and_cache(self):
        self.build()
        (self.vault / 'work' / 'learnings.md').unlink()
        self.assertEqual(self.reads(), [])
        index = self.index()
        self.assertFalse(any(a['file'] == 'work/learnings.md' for a in index['atoms']))
        cache = json.loads((self.build_dir / 'cache.json').read_text(encoding='utf-8'))
        self.assertNotIn('work/learnings.md', cache['files'])
        self.assertEqual(index, self.fresh_index())

    def test_bad_cache_falls_back_to_full_build(self):
        self.build()
        expected = self.index()
        cache = self.build_dir / 'cache.json'
        good = json.loads(cache.read_text(encoding='utf-8'))
        variants = [
            b'{not json',
            b'',
            b'[]',
            json.dumps(dict(good, version=good['version'] + 1)).encode('utf-8'),
            json.dumps(dict(good, banned='other')).encode('utf-8'),
            json.dumps(dict(good, files={'work/learnings.md': {'m': 1, 's': 1, 'k': 'theme', 'a': 5}})).encode('utf-8'),
            json.dumps(dict(good, files={'work/learnings.md': 'x'})).encode('utf-8'),
        ]
        for data in variants:
            cache.write_bytes(data)
            self.build()
            self.assertEqual(self.index(), expected, data[:40])
            self.assertEqual(json.loads(cache.read_text(encoding='utf-8')), good)

    def test_changed_banned_words_invalidate_the_cache(self):
        self.build()
        settings = self.vault / 'settings.md'
        settings.write_text(settings.read_text(encoding='utf-8') + '\n## 機密の扱い（confidentiality）\n\n- 禁止語：会議\n', encoding='utf-8')
        self.build()
        self.assertFalse(any('会議' in a['text'] for a in self.index()['atoms']))

    def test_unwritable_cache_does_not_break_the_index(self):
        self.build_dir.mkdir(parents=True)
        (self.build_dir / 'cache.json').mkdir()    # ファイルを置けない
        self.build()
        self.assertTrue((self.build_dir / 'index.json').is_file())

    def test_cap_keeps_decisions_diary_and_newest_theme_lines(self):
        for old in self.vault.rglob('*.md'):
            os.utime(str(old), (1600000000, 1600000000))
        for number in range(30):
            path = self.vault / 'work' / ('topic%02d.md' % number)
            write(path, '# テーマ%02d\n\n' % number + ''.join('- テーマ%02dの行%02d の内容がここに入る\n' % (number, line) for line in range(5)))
            os.utime(str(path), (1700000000 + number * 100, 1700000000 + number * 100))   # 数字が大きいほど新しい
        self.build()
        everything = self.index()['atoms']
        self.assertGreater(len(everything), 150)
        keep = [a for a in everything if a['file'] == 'decisions.md' or a['file'].startswith('diary/')]
        old_cap = memory_compile.MAX_ATOMS
        memory_compile.MAX_ATOMS = len(keep) + 12
        self.addCleanup(setattr, memory_compile, 'MAX_ATOMS', old_cap)
        self.build()
        atoms = self.index()['atoms']
        self.assertEqual(len(atoms), len(keep) + 12)
        self.assertEqual([a for a in atoms if a['file'] == 'decisions.md' or a['file'].startswith('diary/')], keep)
        topics = set(a['file'] for a in atoms if a['file'].startswith('work/topic'))
        self.assertEqual(topics, set(['work/topic29.md', 'work/topic28.md', 'work/topic27.md']))   # 5 行ずつ、新しい順に 12 行 → 3 ファイル
        files = [a['file'] for a in atoms]
        self.assertLess(files.index('decisions.md'), files.index('work/topic27.md'))   # 並びは 決定ログ・テーマ別・日記
        self.assertLess(files.index('work/topic29.md'), files.index([f for f in files if f.startswith('diary/')][0]))
        self.assertLess(files.index('work/topic27.md'), files.index('work/topic28.md'))   # テーマ別の中はパス順

    def test_large_vault_is_not_truncated_at_the_old_limit(self):
        self.assertGreater(memory_compile.MAX_ATOMS, 4000)
        for number in range(220):
            write(self.vault / 'research' / ('note%03d.md' % number), '# メモ\n\n' + ''.join('- メモ%03dの行%02dの内容が入る\n' % (number, line) for line in range(20)))
        self.build()
        self.assertGreater(len(self.index()['atoms']), 4400)


if __name__ == '__main__':
    unittest.main()
