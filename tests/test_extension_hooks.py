"""外側のプラグインが足せる差し込み口（memory_hooks・plugin_identity）の確認（標準ライブラリだけ）。

差し込みの実体（memory_extension.py）は、このリポジトリには無い。ここでは memory_hooks._ext に偽のモジュールを入れて試す。
"""
import json
import subprocess
import sys
import tempfile
import types
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import memory_boot  # noqa: E402
import memory_compile  # noqa: E402
import memory_hooks  # noqa: E402
import output_format  # noqa: E402
import plugin_identity  # noqa: E402
import usage_categories  # noqa: E402
import vault_check  # noqa: E402
import vault_names  # noqa: E402
import work_config  # noqa: E402
import work_host  # noqa: E402

TODAY = date(2026, 11, 28)

SETTINGS = """# 設定

## 起点ファイルの実名

| 役割 | 実名 |
|---|---|
| 目次 | index.md |
| メモ帳 | memo.md |
| 道具フォルダ | tools-box/ |

## 追加の節

追加の節の本文
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode('utf-8'))


def fake(**attrs):
    return types.SimpleNamespace(**attrs)


class Identity(unittest.TestCase):
    def test_name_comes_from_the_containing_plugin_manifest(self):
        manifest = json.loads((ROOT / '.claude-plugin' / 'plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(plugin_identity.name(), manifest['name'])
        self.assertEqual(plugin_identity.plugin_id(), '%s@%s' % (manifest['name'], manifest['name']))

    def test_other_plugin_name_shows_up_in_strings(self):
        with tempfile.TemporaryDirectory() as folder:
            outer = Path(folder)
            write(outer / '.claude-plugin' / 'plugin.json', json.dumps({'name': 'outer-plugin', 'repository': 'https://github.com/someone/outer-plugin'}))
            with mock.patch.object(plugin_identity, 'ROOT', outer):
                self.assertEqual(plugin_identity.name(), 'outer-plugin')
                self.assertEqual(plugin_identity.repo(), 'someone/outer-plugin')
                self.assertEqual(plugin_identity.accepted_ids(), ('outer-plugin@outer-plugin',))
                self.assertEqual(plugin_identity.install_names()[-1], 'outer-plugin')
                self.assertEqual(plugin_identity.install_names(own_first=True)[0], 'outer-plugin')
                self.assertIn('outer-plugin', memory_boot.rules(vault_names.parse('')))
                self.assertIn('outer-plugin', memory_boot.NOT_CONFIGURED.replace('memory-dreaming', 'outer-plugin'))

    def test_missing_manifest_falls_back_to_memory_dreaming(self):
        with tempfile.TemporaryDirectory() as folder:
            with mock.patch.object(plugin_identity, 'ROOT', Path(folder)):
                self.assertEqual(plugin_identity.name(), 'memory-dreaming')
                self.assertIsNone(plugin_identity.repo())

    def test_legacy_ids_for_one_memory(self):
        with mock.patch.object(plugin_identity, 'name', return_value='one-memory'):
            self.assertIn('agent-memory-dreaming@agent-memory-dreaming', plugin_identity.accepted_ids())

    def test_output_format_and_boot_use_the_name(self):
        self.assertIn('（%s）' % plugin_identity.name(), output_format.INSTRUCTION)
        self.assertIn('（%s）' % plugin_identity.name(), memory_boot.RULES)
        self.assertIn('%s:setup' % plugin_identity.name(), memory_boot.NOT_CONFIGURED)

    def test_work_host_lists_known_plugin_names(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch('pathlib.Path.home', return_value=Path(folder)):
            for name in plugin_identity.install_names():
                (Path(folder) / '.gemini' / 'config' / 'plugins' / name).mkdir(parents=True)
            found = [p.name for p in work_host.plugin_dirs('antigravity')]
            self.assertEqual(sorted(found), sorted(plugin_identity.install_names()))


class Loader(unittest.TestCase):
    def test_without_extension_nothing_changes(self):
        with mock.patch.object(memory_hooks, '_ext', None):
            self.assertFalse(memory_hooks.has_extension())
            self.assertIsNone(memory_hooks.get('NAMES'))
            self.assertEqual(memory_hooks.get('NAMES', {}), {})
            self.assertIsNone(memory_hooks.call('context_sections', None, None, None, True))
            self.assertEqual(vault_names.roles(), vault_names.ROLES)
            self.assertEqual(vault_names.folder_keys(), vault_names.FOLDER_KEYS)

    def test_no_extension_module_ships_in_this_repo(self):
        self.assertFalse((SCRIPTS / 'memory_extension.py').exists())

    def test_a_failing_hook_returns_none(self):
        def boom(*args):
            raise RuntimeError('x')
        with mock.patch.object(memory_hooks, '_ext', fake(context_sections=boom)):
            self.assertIsNone(memory_hooks.call('context_sections', None, None, None, True))
            self.assertEqual(memory_boot.extension_sections(None, None, None, True), [])


class Names(unittest.TestCase):
    EXT = fake(NAMES={'メモ帳': ('memo', 'memo.md'), '道具フォルダ': ('toolbox', 'tools')},
               FOLDER_KEYS=('toolbox',), ROOT_FILE_KEYS=('memo',), KEY_HEADINGS=('追加の節',))

    def test_extra_names_are_read_with_defaults(self):
        with mock.patch.object(memory_hooks, '_ext', self.EXT):
            names = vault_names.parse('')
            self.assertEqual((names['memo'], names['toolbox']), ('memo.md', 'tools'))
            names = vault_names.parse(SETTINGS)
            self.assertEqual((names['memo'], names['toolbox']), ('memo.md', 'tools-box'))
            self.assertIn('toolbox', names['declared'])
        self.assertNotIn('memo', vault_names.parse(SETTINGS))

    def test_vault_check_accepts_extra_root_files(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(memory_hooks, '_ext', self.EXT):
            root = Path(folder)
            write(root / 'settings.md', SETTINGS)
            write(root / 'index.md', '# 目次\n')
            write(root / 'memo.md', '# メモ\n')
            write(root / 'stray.md', 'はみ出し\n')
            report = vault_check.build(root, TODAY)
            self.assertEqual(report['root_extra'], ['stray.md'])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write(root / 'settings.md', SETTINGS)
            write(root / 'memo.md', '# メモ\n')
            self.assertIn('memo.md', vault_check.build(root, TODAY)['root_extra'])

    def test_compile_skips_extra_folders(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(memory_hooks, '_ext', self.EXT):
            vault = Path(folder)
            write(vault / 'settings.md', SETTINGS)
            write(vault / 'decisions.md', '# 決定\n\n- 2026-11-20 [仕事] 決めたこと\n')
            write(vault / 'profile' / 'a.md', '- 好みの行は返信を結論から書くこと\n')
            write(vault / 'tools-box' / 'procedure.md', '- 手順の行は道具の使い方を説明するもの\n')
            result = memory_compile.compile_vault(vault, TODAY)
            self.assertTrue(result['ok'], result)
            text = (vault / '.agent' / 'build' / 'index.json').read_text(encoding='utf-8')
            self.assertIn('好みの行', text)
            self.assertNotIn('手順の行', text)

    def test_boot_picks_extra_headings_and_sections(self):
        ext = fake(KEY_HEADINGS=('追加の節',), context_sections=lambda vault, names, host, side: ['追加の文脈 %s %s' % (host, side)])
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(memory_hooks, '_ext', ext):
            vault = Path(folder)
            write(vault / 'settings.md', SETTINGS)
            text = memory_boot.local_context(vault, TODAY, host='codex', side_effects=False)
            self.assertIn('追加の節の本文', text)
            self.assertIn('追加の文脈 codex False', text)
            self.assertIn('追加の文脈 None True', memory_boot.connector_context('どこか'))
        with tempfile.TemporaryDirectory() as folder:
            vault = Path(folder)
            write(vault / 'settings.md', SETTINGS)
            text = memory_boot.local_context(vault, TODAY)
            self.assertNotIn('追加の節の本文', text)
            self.assertNotIn('追加の文脈', text)


class SmallGenerics(unittest.TestCase):
    def test_usage_categories_reads_legacy_heading_only_when_new_one_is_absent(self):
        legacy = '# 設定\n\n## AI利用の分類（ai-usage）\n\n- 経理: 請求書, 仕訳\n- 除外: 懇親会\n'
        self.assertEqual(usage_categories.parse_rules(legacy), [('経理', ['請求書', '仕訳'])])
        self.assertEqual(usage_categories.parse_options(legacy), (['懇親会'], []))
        new = '# 設定\n\n## ログの分類（log-categories）\n\n- 開発系: 設計\n\n## AI利用の分類（ai-usage）\n\n- 経理: 請求書\n'
        self.assertEqual(usage_categories.parse_rules(new), [('開発系', ['設計'])])
        self.assertEqual(usage_categories.parse_rules('# 設定\n'), [])

    def test_friendly_error_is_shared_by_friendly_errors(self):
        class Custom(work_config.FriendlyError):
            pass
        self.assertTrue(issubclass(work_config.VaultNotConfigured, work_config.FriendlyError))
        code = ('import sys; sys.path.insert(0, %r); import work_config\n'
                'class Custom(work_config.FriendlyError): pass\n'
                'work_config.friendly_errors(); raise Custom("案内の文")' % str(SCRIPTS))
        done = subprocess.run([sys.executable, '-X', 'utf8', '-c', code], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(done.returncode, 2)
        self.assertIn('案内の文', done.stderr)
        self.assertNotIn('Traceback', done.stderr)


if __name__ == '__main__':
    unittest.main()
