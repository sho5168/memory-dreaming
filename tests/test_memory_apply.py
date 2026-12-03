import io
import json
import os
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout

from helpers import HomeCase, topic
import memory_apply as ma
import memory_backup as mb


class Apply(HomeCase):
    def setUp(self):
        super().setUp()
        self.write('MEMORY.md', '- [A](a.md)\n- [B](b.md)\n')
        self.write('a.md', topic('a', 'a', 'user', 'old text'))
        self.write('b.md', topic('b', 'b', 'user', 'stale'))

    def plan(self, ops, **kw):
        base = ma.snapshot(self.memory)
        for op in ops:
            if op.get('path') and op['path'] not in base:
                base[op['path']] = None
        data = {'memory_dir': str(self.memory), 'base_hashes': base, 'ops': ops}
        data.update(kw)
        return data

    OPS = [
        {'op': 'write_file', 'path': 'a.md', 'content': topic('a', 'a', 'user', 'new text')},
        {'op': 'write_file', 'path': 'c.md', 'content': topic('c', 'c', 'project', 'fresh')},
        {'op': 'archive_file', 'path': 'b.md', 'reason': 'stale'},
        {'op': 'update_index', 'content': '- [A](a.md)\n- [C](c.md)\n'},
    ]

    def test_dry_run_writes_nothing_and_shows_diff(self):
        before = ma.snapshot(self.memory)
        result = ma.run(self.plan(self.OPS))
        self.assertEqual(result['status'], 'dry-run')
        self.assertIn('-old text', result['diff'])
        self.assertIn('+new text', result['diff'])
        self.assertIn('# archive: b.md -> archive/', result['diff'])
        self.assertEqual(ma.snapshot(self.memory), before)
        self.assertEqual(mb.list_backups('demo'), [])

    def test_apply_backs_up_then_writes_and_never_deletes(self):
        b_text = (self.memory / 'b.md').read_text(encoding='utf-8')
        result = ma.run(self.plan(self.OPS), apply=True)
        self.assertEqual(result['status'], 'applied')
        self.assertIn('new text', (self.memory / 'a.md').read_text(encoding='utf-8'))
        self.assertTrue((self.memory / 'c.md').is_file())
        self.assertEqual((self.memory / 'MEMORY.md').read_text(encoding='utf-8'), '- [A](a.md)\n- [C](c.md)\n')
        self.assertFalse((self.memory / 'b.md').exists())
        archived = list((self.memory / 'archive').rglob('b.md'))
        self.assertEqual(len(archived), 1)
        text = archived[0].read_text(encoding='utf-8')
        self.assertTrue(text.startswith('<!-- archived by memory-dreaming'))
        self.assertTrue(text.endswith(b_text))
        backup = ma.Path(result['backup'])
        self.assertIn('old text', (backup / 'memory' / 'a.md').read_text(encoding='utf-8'))
        self.assertTrue((backup / 'memory' / 'b.md').is_file())
        self.assertEqual(list(self.memory.glob('*.dream-tmp')), [])

    def test_refuses_when_file_changed_since_plan(self):
        plan = self.plan(self.OPS)
        self.write('a.md', topic('a', 'a', 'user', 'edited meanwhile'))
        result = ma.run(plan, apply=True)
        self.assertEqual(result['status'], 'refused')
        self.assertIn('a.md', result['reason'])
        self.assertIn('edited meanwhile', (self.memory / 'a.md').read_text(encoding='utf-8'))
        self.assertEqual(mb.list_backups('demo'), [])

    def test_refuses_when_new_file_appeared(self):
        plan = self.plan([{'op': 'write_file', 'path': 'c.md', 'content': 'x'}])
        self.write('c.md', 'someone made it')
        self.assertEqual(ma.run(plan, apply=True)['status'], 'refused')

    def test_refuses_when_recently_modified(self):
        plan = self.plan(self.OPS)
        os.utime(str(self.memory / 'a.md'), (time.time(), time.time()))
        plan['base_hashes'].update(ma.snapshot(self.memory))
        result = ma.run(plan, apply=True)
        self.assertEqual(result['status'], 'refused')
        self.assertIn('10', result['reason'])
        self.assertEqual(ma.run(plan, apply=True, idle_minutes=0)['status'], 'applied')

    def test_requires_base_hashes(self):
        plan = self.plan(self.OPS)
        del plan['base_hashes']['a.md']
        with self.assertRaises(ma.PlanError):
            ma.run(plan, apply=True)
        plan['base_hashes'] = None
        with self.assertRaises(ma.PlanError):
            ma.run(plan, apply=True)

    def test_rejects_unsafe_paths_and_ops(self):
        for bad in ('../x.md', '/etc/x.md', 'a/../../x.md', 'archive/x.md', 'x.txt', 'c:/x.md', 'a\\b.md', ''):
            with self.subTest(path=bad), self.assertRaises(ma.PlanError):
                ma.run(self.plan([{'op': 'write_file', 'path': bad, 'content': 'x'}]))
        for ops in ([{'op': 'delete_file', 'path': 'a.md'}], [], [{'op': 'write_file', 'path': 'a.md'}],
                    [{'op': 'archive_file', 'path': 'MEMORY.md'}], [{'op': 'archive_file', 'path': 'nope.md'}],
                    [{'op': 'write_file', 'path': 'a.md', 'content': 'x'}] * 2):
            with self.subTest(ops=ops), self.assertRaises(ma.PlanError):
                ma.run(self.plan(ops))

    def test_archive_name_collision(self):
        self.write('x/b.md', 'other')
        ops = [{'op': 'archive_file', 'path': 'b.md'}, {'op': 'archive_file', 'path': 'x/b.md'}]
        ma.run(self.plan(ops), apply=True)
        self.assertEqual(len(list((self.memory / 'archive').rglob('*.md'))), 2)

    def test_user_claude_md_is_backed_up_and_written(self):
        claude_md = self.config / 'CLAUDE.md'
        claude_md.write_text('before', encoding='utf-8')
        os.utime(str(claude_md), (1_000_000_000, 1_000_000_000))
        plan = self.plan([{'op': 'write_file', 'target': 'user_claude_md', 'content': 'after'}])
        plan['base_hashes'][ma.CLAUDE_MD_KEY] = ma.sha256_file(claude_md)
        result = ma.run(plan, apply=True)
        self.assertEqual(result['status'], 'applied')
        self.assertEqual(claude_md.read_text(encoding='utf-8'), 'after')
        self.assertEqual((ma.Path(result['backup']) / 'extra' / 'CLAUDE.md').read_text(), 'before')

    def test_cli(self):
        plan_path = self.home / 'plan.json'
        plan_path.write_text(json.dumps(self.plan(self.OPS)), encoding='utf-8')
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(ma.main([str(plan_path)]), 0)
        self.assertIn('dry-run', out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(ma.main([str(plan_path), '--apply']), 0)
        self.assertIn('適用した', out.getvalue())
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(ma.main([str(plan_path), '--apply']), 2)  # 2回目は計画と食い違う
            self.assertEqual(ma.main([str(self.home / 'nope.json')]), 2)
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(ma.main(['snapshot', '--memory-dir', str(self.memory)]), 0)
        self.assertIn('MEMORY.md', json.loads(out.getvalue()))


if __name__ == '__main__':
    unittest.main()
