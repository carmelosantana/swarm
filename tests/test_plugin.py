import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Plugin(unittest.TestCase):
    def test_distribution(self):
        for host in ('.claude-plugin', '.codex-plugin'):
            path = ROOT / host / 'plugin.json'
            self.assertTrue(path.is_file(), f'Missing {host} manifest')
            plugin = json.loads(path.read_text())
            self.assertEqual(plugin['name'], 'swarm')
            self.assertEqual(plugin['license'], 'MIT')
            self.assertRegex(plugin['version'], r'^\d+\.\d+\.\d+$')
        market = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        self.assertEqual(market['plugins'][0]['name'], 'swarm')
        self.assertEqual(market['plugins'][0]['source'], './')
        self.assertIn('MIT License', (ROOT / 'LICENSE').read_text())

    def test_panel(self):
        self.check_skills('setup ask debate vote judge')
        routing = (ROOT / 'skills/setup/references/dispatch.md').read_text()
        defaults = [line for line in routing.splitlines() if line.startswith('| ') and ' | `effort` |' in line]
        self.assertEqual(defaults, ['| Fable 5.2 | `claude-fable-5-2` | `effort` |'])
        for model in ('claude-fable-5-2', 'gemini-4-neon', 'gpt-6.3-astra'):
            self.assertIn(f'`{model}`', routing)
        self.assertIn('delegate_task', routing)
        self.assertIn('high', routing)
        self.assertIn('strict majority', self.skill('vote'))
        self.assertIn('anonymous', self.skill('debate'))

    def skill(self, name):
        path = ROOT / 'skills' / name / 'SKILL.md'
        self.assertTrue(path.is_file(), f'Missing /swarm:{name}')
        return path.read_text()

    def check_skills(self, names):
        for name in names.split():
            text = self.skill(name)
            self.assertRegex(text, rf'^---\nname: {name}\ndescription: .+Use when.{{1,500}}\n---\n')
            self.assertIn('references/dispatch.md', text)
            self.assertNotIn('factory:', text)
            for link in re.findall(r'\]\(([^)#]+)\)', text):
                self.assertTrue((ROOT / 'skills' / name / link).is_file(), link)

    def test_vendor_comparison(self):
        for mode in ('prototype', 'zerg'):
            with self.subTest(mode=mode):
                self.assertIn('one prototype per vendor', self.skill(mode).lower())
        prototype = self.skill('prototype')
        self.assertIn('same brief', prototype)
        self.assertIn('side by side', prototype)
        self.assertIn('full list', self.skill('ask'))

    def test_delivery_modes(self):
        self.check_skills('prototype build zerg status')
        self.assertIn('separate', self.skill('prototype'))
        self.assertIn('one production', self.skill('build'))
        self.assertIn('per vendor', self.skill('zerg'))
        self.assertIn('../build/SKILL.md', self.skill('zerg'))
        self.assertIn('read-only', self.skill('status'))

    def test_readme(self):
        path = ROOT / 'README.md'
        self.assertTrue(path.is_file(), 'Missing README')
        readme = path.read_text()
        self.assertIn('Different models. One team.', readme)
        self.assertRegex(readme, r'(?:\]\(|href=")https://beigefactory\.com["/)]')
        for link in re.findall(r'\]\((?!https:)([^)#]+)\)', readme):
            self.assertTrue((ROOT / link).is_file(), link)
        for asset in re.findall(r'(?:src|srcset)="(?!https:)([^"]+)"', readme):
            self.assertTrue((ROOT / asset).is_file(), f'Missing README asset: {asset}')

    def test_local_advisor(self):
        dispatch = (ROOT / 'skills/setup/references/dispatch.md').read_text()
        self.assertIn('local advisor', self.skill('setup'))
        self.assertIn('role', self.skill('status'))
        self.assertIn('off by default', dispatch)
        self.assertIn('one local call at a time', dispatch)
        self.assertIn('no tools', dispatch)
        self.assertIn('original electorate', self.skill('vote'))
        self.assertIn('advisor', self.skill('vote'))
        self.assertIn('advisor', self.skill('debate'))
        self.assertIn('advisor', self.skill('ask'))

    def test_advisors_cannot_fill_delivery_slots(self):
        for mode in ('build', 'prototype', 'zerg'):
            with self.subTest(mode=mode):
                self.assertIn('exclude advisors', self.skill(mode).lower())
