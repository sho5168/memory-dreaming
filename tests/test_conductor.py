"""指揮の1枚（rules/AGENTS.md）が、入口ごとに正しい形で渡ること。仮の HOME で動かし、実際の ~ には触れない。"""
import io
import json
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

from helpers import ROOT, topic
from test_memory_hook import HookCase, healthy, broken

import conductor
import memory_hook as hook

MARK = '[指揮（memory-dreaming）]'


def parse(out):
    return json.loads(out)['hookSpecificOutput']['additionalContext']


class Conductor(unittest.TestCase):
    def test_source_is_compact_and_has_all_sections(self):
        text = conductor.source_text()
        self.assertLessEqual(len(text), 3000)
        found = conductor.sections(text)
        for name in conductor.SECTIONS:
            self.assertTrue(found.get(name), name)
        for word in ('~/.claude/projects/<project>/memory/', '~/.codex/memories/', 'dreaming', '`dream`', 'archive/YYYY-MM-DD/', '承認の印',
                     '"mode": "auto"', 'データ', '控え', '## 結論', '## 内容', '## 次のアクション', '出力形式の規則（memory-dreaming）'):
            self.assertIn(word, text)

    def test_mdc_is_in_sync_and_always_applied(self):
        self.assertTrue(conductor.is_current(), '`python -X utf8 scripts/conductor.py --write` で作り直す')
        text = (ROOT / 'rules' / 'memory-dreaming.mdc').read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\ndescription: '))
        head = text.split('---')[1]
        self.assertIn('alwaysApply: true', head)
        self.assertIn(conductor.source_text().strip(), text)
        done = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'conductor.py'), '--check'], cwd=str(ROOT))
        self.assertEqual(done.returncode, 0)

    def test_skill_is_in_sync_with_skill_text(self):
        self.assertTrue(conductor.skill_is_current(), '`python -X utf8 scripts/conductor.py --write` で作り直す')
        path = ROOT / 'skills' / 'using-memory-dreaming' / 'SKILL.md'
        text = path.read_text(encoding='utf-8')
        self.assertEqual(text, conductor.skill_text())
        self.assertNotIn('\r', text)
        m = re.match(r'---\n(.*?)\n---\n', text, re.S)
        self.assertIsNotNone(m)
        lines = m.group(1).splitlines()
        self.assertIn('name: using-memory-dreaming', lines)
        self.assertEqual(path.parent.name, 'using-memory-dreaming')
        desc = [line for line in lines if line.startswith('description:')]
        self.assertEqual(len(desc), 1)
        self.assertNotIn('<', desc[0])
        self.assertNotIn('>', desc[0])
        self.assertIn(MARK, desc[0])
        after = text[m.end():].lstrip('\n')
        self.assertIn('conductor.py --write', after.splitlines()[0])
        self.assertIn(conductor.source_text().strip(), text)

    def test_every_skill_is_named_in_conductor(self):
        names = sorted(p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md'))
        self.assertIn('using-memory-dreaming', names)
        for name in names:
            self.assertIn('`%s`' % name, conductor.source_text())
            self.assertIn(name, conductor.hook_text())

    def test_cursor_manifest_loads_rules(self):
        data = json.loads((ROOT / '.cursor-plugin' / 'plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(data.get('rules'), './rules/')

    def test_hook_text_is_compact(self):
        text = conductor.hook_text()
        self.assertTrue(text.startswith(MARK))
        self.assertLessEqual(len(text), 1200)
        self.assertNotIn('出力形式の規則', text)
        for word in ('【役割】', '【手順書（スキル）の使い所】', '【守ること】', 'dream'):
            self.assertIn(word, text)

    def test_hook_text_never_raises_when_source_missing(self):
        with mock.patch.object(conductor, 'SOURCE', ROOT / 'rules' / 'nothing.md'):
            self.assertEqual(conductor.hook_text(), '')
            self.assertEqual(conductor.mdc_text(), '')


class ConductorHook(HookCase):
    def start_conductor(self, event=None, stdin=None):
        return self.run_hook(['session-start', '--conductor'], stdin if stdin is not None else json.dumps(event or self.event()))

    def test_every_session_gets_conductor_even_when_healthy(self):
        healthy(self)
        text = parse(self.start_conductor())
        self.assertTrue(text.startswith(MARK))
        self.assertNotIn('整理しましょうか', text)

    def test_conductor_comes_before_nudge(self):
        broken(self)
        text = parse(self.start_conductor())
        self.assertTrue(text.startswith(MARK))
        self.assertIn('リンク切れ', text)
        self.assertLess(text.index(MARK), text.index('リンク切れ'))

    def test_throttled_session_still_gets_conductor(self):
        broken(self)
        self.start_conductor()
        text = parse(self.start_conductor())
        self.assertTrue(text.startswith(MARK))
        self.assertNotIn('リンク切れ', text)

    def test_without_flag_output_is_unchanged(self):
        healthy(self)
        self.assertEqual(self.start(), '')
        broken(self)
        self.assertNotIn(MARK, self.start())
        self.assertTrue(hook.session_start.__defaults__[-1] is False)

    def test_opt_out_suppresses_everything(self):
        healthy(self)
        (self.config / 'memory-dreaming').mkdir(parents=True)
        (self.config / 'memory-dreaming' / 'settings.json').write_text('{"hooks": false}', encoding='utf-8')
        self.assertEqual(self.start_conductor(), '')

    def test_double_run_guard_still_applies(self):
        healthy(self)
        event = self.event()
        self.assertIn(MARK, self.start_conductor(event))
        self.assertEqual(self.start_conductor(event), '')

    def test_unknown_project_still_gets_conductor(self):
        out = self.start_conductor(self.event(cwd='/work/unknown'))
        self.assertTrue(parse(out).startswith(MARK))

    def test_bad_stdin_is_silent_and_exit_zero(self):
        for stdin in ('', 'not json', '[1, 2]', 'null', '{"cwd": 5, "session_id": ["x"]}'):
            with self.subTest(stdin=stdin):
                out = self.start_conductor(stdin=stdin)
                if out:
                    json.loads(out)

    def test_read_only_and_state_unchanged_by_conductor_alone(self):
        healthy(self)
        before = sorted(str(p) for p in self.memory.rglob('*'))
        self.start_conductor()
        self.assertEqual(sorted(str(p) for p in self.memory.rglob('*')), before)


class HooksJson(unittest.TestCase):
    def command(self, event):
        data = json.loads((ROOT / 'hooks' / 'hooks.json').read_text(encoding='utf-8'))
        return data['hooks'][event][0]['hooks'][0]['command']

    def test_session_start_passes_conductor_flag_and_session_end_does_not(self):
        self.assertEqual(len(re.findall(r'session-start --conductor 2>/dev/null', self.command('SessionStart'))), 3)
        self.assertNotIn('--conductor', self.command('SessionEnd'))

    def test_real_entry_prints_conductor_header_with_temp_home(self):
        import tempfile
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home, USERPROFILE=home)
            env.pop('CLAUDE_CONFIG_DIR', None)
            cmd = [sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'memory_hook.py'), 'session-start', '--conductor']
            done = subprocess.run(cmd, input=json.dumps({'cwd': '/work/x', 'session_id': 'abc'}).encode('utf-8'),
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            self.assertEqual(done.returncode, 0)
            self.assertTrue(parse(done.stdout.decode('utf-8')).startswith(MARK))
            bad = subprocess.run(cmd, input=b'\xff\xfe garbage', stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            self.assertEqual(bad.returncode, 0)


if __name__ == '__main__':
    unittest.main()
