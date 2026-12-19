import unittest
from pathlib import Path

TASKS = (Path(__file__).resolve().parents[1] / 'roles/agent_host/tasks/main.yml').read_text(encoding='utf-8')


class AgentHostSafetyTests(unittest.TestCase):
    def test_existing_identity_requires_root_marker(self):
        self.assertIn('getent_passwd', TASKS)
        self.assertIn('agent_host_marker.stat.uid == 0', TASKS)
        self.assertLess(TASKS.index('Validate existing identity ownership'), TASKS.index('Create isolated system group'))

    def test_no_supplementary_groups_or_sudo(self):
        self.assertIn('groups: ""', TASKS)
        self.assertIn('append: false', TASKS)
        self.assertIn('sudo -n -l -U', TASKS)
