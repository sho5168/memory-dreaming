import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from helpers import HomeCase, topic
import memory_backup as mb


class Backup(HomeCase):
    def test_snapshot_copies_memory_and_extra(self):
        self.write('MEMORY.md', '- [A](a.md)\n')
        self.write('sub/a.md', topic())
        claude_md = self.config / 'CLAUDE.md'
        claude_md.write_text('rules')
        dest = mb.backup(self.memory, 'demo', [claude_md, self.home / 'missing.md'], now=1_800_000_000)
        self.assertTrue(str(dest).startswith(str(self.config / 'memory-dreaming' / 'backups' / 'demo')))
        self.assertEqual((dest / 'memory' / 'sub' / 'a.md').read_text(encoding='utf-8'), topic())
        self.assertEqual((dest / 'extra' / 'CLAUDE.md').read_text(), 'rules')
        self.assertFalse((dest / 'extra' / 'missing.md').exists())
        self.assertTrue((dest / 'manifest.json').is_file())

    def test_same_second_does_not_collide(self):
        self.write('MEMORY.md', 'x')
        a = mb.backup(self.memory, 'demo', now=1_800_000_000)
        b = mb.backup(self.memory, 'demo', now=1_800_000_000)
        self.assertNotEqual(a, b)

    def test_keeps_last_n(self):
        self.write('MEMORY.md', 'x')
        made = [mb.backup(self.memory, 'demo', keep=3, now=1_800_000_000 + i * 10) for i in range(5)]
        left = mb.list_backups('demo')
        self.assertEqual(left, sorted(made)[-3:])

    def test_original_untouched(self):
        p = self.write('MEMORY.md', 'x')
        mb.backup(self.memory, 'demo')
        self.assertEqual(p.read_text(), 'x')

    def test_cli(self):
        self.write('MEMORY.md', 'x')
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(mb.main(['--project', 'demo', '--with-claude-md']), 0)
            self.assertEqual(mb.main(['--project', 'nope']), 2)
        self.assertEqual(len(mb.list_backups('demo')), 1)


if __name__ == '__main__':
    unittest.main()
