"""外部レビューで見つかった不具合の回帰試験: Codex のメモリは、目次の上限を当てず、整理しないフォルダを数えない（仮の HOME だけを使う）。"""
import unittest
from unittest import mock

from helpers import HomeCase
import memory_hook as hook


class CodexHookScan(HomeCase):
    def test_quick_scan_skips_codex_protected_entries(self):
        self.write('MEMORY.md', 'x\n')
        self.write('a.md', 'a')
        self.write('rollout_summaries/r.md', 'r')
        self.write('skills/s/SKILL.md', 's')
        self.write('raw_memories.md', 'raw')
        self.assertEqual(hook.quick_scan(self.memory, 'claude')[2], 4)
        self.assertEqual(hook.quick_scan(self.memory, 'codex')[2], 1)

    def test_codex_long_index_does_not_disable_throttling(self):
        self.write('MEMORY.md', 'line\n' * 400)
        found = {'name': 'codex', 'memory_dir': self.memory, 'host': 'codex'}
        state = {'projects': {'codex': {'last_check': 1000.0}}}
        with mock.patch.object(hook, 'read_state', return_value=state), \
                mock.patch.object(hook, 'pending_path', return_value=self.home / 'none'), \
                mock.patch.object(hook.mc, 'analyze') as analyze:
            result = hook.nudge_context(found, now=1000.0 + 60)
        analyze.assert_not_called()   # 直近に点検済みなら、行数だけでは間引きを外さない
        self.assertIsNone(result)

    def test_claude_long_index_is_still_hard(self):
        self.write('MEMORY.md', 'line\n' * 400)
        found = {'name': 'demo', 'memory_dir': self.memory}
        state = {'projects': {'demo': {'last_check': 1000.0}}}
        with mock.patch.object(hook, 'read_state', return_value=state), \
                mock.patch.object(hook, 'pending_path', return_value=self.home / 'none'), \
                mock.patch.object(hook, 'update_project_state'):
            result = hook.nudge_context(found, now=1000.0 + 60)
        self.assertIsNotNone(result)


if __name__ == '__main__':
    unittest.main()
