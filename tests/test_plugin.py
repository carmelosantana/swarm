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

    def test_strength_defaults(self):
        expected = {
            'Claude': ['claude-sonnet-5-6', 'claude-opus-5-5', 'claude-opus-5-6', 'claude-opus-5-6', 'claude-fable-5-2'],
            'Codex': ['gpt-6-luna', 'gpt-6.1-terra', 'gpt-6.2-sol', 'gpt-6.3-astra', 'gpt-6.3-astra'],
        }
        for path in ('skills/setup/references/dispatch.md', 'README.md'):
            text = (ROOT / path).read_text()
            for vendor, models in expected.items():
                with self.subTest(path=path, vendor=vendor):
                    row = next(line for line in text.replace('**', '').splitlines()
                               if line.startswith(f'| {vendor} |'))
                    self.assertEqual(re.findall(r'`([^`]+)`', row)[:5], models)
            self.assertIn('Pro (high) | Max (highest supported)', text)

    def test_panel(self):
        self.check_skills('setup ask debate vote judge')
        routing = (ROOT / 'skills/setup/references/dispatch.md').read_text()
        self.assertIn('`claude-opus-5-6`', routing)
        for model in (
            'gpt-6-luna',
            'gpt-6.1-terra',
            'gpt-6.3-astra',
            'claude-sonnet-5-6',
            'claude-opus-5-6',
            'claude-fable-5-2',
            'gemini-4-hydrogen',
            'gemini-helium',
            'gemini-4-neon',
            'muse-spark-1.3',
            'muse-ember-1.1',
            'muse-wonder-1.0',
        ):
            self.assertIn(f'`{model}`', routing)
        self.assertIn('delegate_task', routing)
        self.assertIn('medium', routing.lower())
        self.assertIn('high', routing.lower())
        self.assertIn('strict majority', self.skill('vote'))
        self.assertIn('anonymous', self.skill('debate'))

    def test_modes_and_pacing(self):
        routing = (ROOT / 'skills/setup/references/dispatch.md').read_text().lower()
        setup = self.skill('setup').lower()
        zerg = self.skill('zerg').lower()
        status = self.skill('status').lower()
        for mode in ('eco', 'auto', 'pro', 'max'):
            self.assertIn(mode, routing)
            self.assertIn(mode, setup)
        for size in ('solo', 'small', 'balanced', 'large', 'full'):
            self.assertIn(size, routing)
        for phrase in ('use the big models', 'frontier models', 'latest models'):
            self.assertIn(phrase, routing)
        self.assertIn('under pace', routing)
        self.assertIn('20%', routing)
        self.assertIn('escalation', routing)
        self.assertIn('never silently downgrade', routing)
        self.assertIn('pace', setup)
        self.assertIn('pace', status)
        for mode in ('eco', 'pro', 'max'):
            self.assertIn(mode, zerg)

    def test_guide_and_readme_modes(self):
        readme = (ROOT / 'README.md').read_text().lower()
        guide = (ROOT / 'GUIDE.md').read_text().lower()
        for doc in (readme, guide):
            for term in ('eco', 'auto', 'pro', 'max', 'pace', 'muse', 'grok build', 'antigravity'):
                self.assertIn(term, doc)
        for phrase in ('use the big models', 'frontier models', 'latest models'):
            self.assertIn(phrase, readme)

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

    def test_eligible_routes(self):
        dispatch = (ROOT / 'skills/setup/references/dispatch.md').read_text()
        for text in (dispatch, (ROOT / 'README.md').read_text()):
            row = next(line for line in text.splitlines() if line.startswith('| ') and 'Grok Build' in line)
            cells = [cell.strip() for cell in row.strip('|').split('|')]
            self.assertEqual(cells[1:6], ['Composer 2.5'] * 2 + ['Grok 4.7'] * 3)
        self.assertIn('Exclude Ollama', dispatch)
        self.assertIn('eligible', self.skill('zerg'))
        self.assertIn('original electorate', self.skill('vote'))
        for path in (ROOT / 'skills').rglob('*.md'):
            self.assertNotRegex(path.read_text().lower(), r'\badvisors?\b|qwen|glm-5|\| ollama')

    def test_prototype_automatically_judges(self):
        prototype = self.skill('prototype')
        self.assertIn('/swarm:judge', prototype)
        self.assertIn('../judge/SKILL.md', prototype)
        self.assertIn('../swarm-judge/SKILL.md', prototype)
        self.assertIn('score.py --prototype', self.skill('judge'))
        self.assertNotIn('Recommend a winner', prototype)
