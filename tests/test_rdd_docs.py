"""Offline reader directory and link checks."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.check_rdd_docs import ROOT, check_contract, check_directory, check_examples, check_homepage, check_local_links


class ReaderDocsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = (ROOT / 'docs/coverage.md').read_text(encoding='utf-8')

    def test_current_guide_and_contract(self):
        self.assertEqual(check_directory(self.guide), [])
        self.assertEqual(check_directory((ROOT / 'README.md').read_text(encoding='utf-8')), [])
        self.assertEqual(check_contract(ROOT / 'contracts/directory.json'), [])
        self.assertEqual(check_examples(self.guide, ROOT), [])
        self.assertEqual((ROOT / 'CLAUDE.md').read_text(encoding='utf-8').strip(), '@AGENTS.md')
        self.assertEqual(check_local_links(ROOT, ('README.md', 'docs/README.md', 'docs/coverage.md', 'docs/release.md')), [])

    def test_missing_heading_and_wrong_link_are_rejected(self):
        missing = self.guide.replace('## ELIG\n', '## Other\n', 1)
        self.assertIn('ELIG: expected exactly one heading', check_directory(missing))
        url = 'https://www.ecfr.gov/current/title-12/part-613'
        wrong = self.guide.replace(url, 'https://www.ecfr.gov/current/title-12/part-614', 1)
        self.assertIn('ELIG: missing exact primary authority link', check_directory(wrong))
        moved = self.guide.replace(f'[Primary authority]({url})', '[Primary authority](https://example.org)', 1)
        moved += f'\n[Unrelated link]({url})\n'
        self.assertIn('ELIG: missing exact primary authority link', check_directory(moved))

    def test_readme_requires_its_own_complete_directory(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertEqual(check_homepage(readme), [])
        self.assertTrue(check_homepage(readme.replace('https://github.com/dullroar/compliance_poc', 'https://example.org', 1)))
        self.assertIn('ELIG: expected exactly one heading', check_directory(readme.replace('## ELIG\n', '', 1)))
        url = 'https://www.ecfr.gov/current/title-12/part-613'
        self.assertIn('ELIG: missing exact primary authority link', check_directory(readme.replace(url, 'https://example.org', 1)))

    def test_expansion_supplement_and_umbrella_are_scoped(self):
        bad = self.guide.replace('Borrower Eligibility and Scope of Financing', 'Eligibility', 1)
        self.assertIn('ELIG: missing exact expansion', check_directory(bad))
        supplement = 'https://www.consumerfinance.gov/rules-policy/regulations/1002/14/'
        bad = self.guide.replace(supplement, 'https://example.org/valuation', 1)
        self.assertIn('ECOA: missing supplemental authority link', check_directory(bad))
        bad = self.guide.replace('## TILA / Reg Z', '## Other umbrella', 1)
        self.assertIn('TILA / Reg Z: expected exactly one umbrella heading', check_directory(bad))
        bad = self.guide.replace('## Auditor', '## ELIG\n\n## Auditor', 1)
        self.assertIn('ELIG: expected exactly one heading', check_directory(bad))
        bad = self.guide.replace('## Auditor', '## Audit result', 1)
        self.assertIn('Auditor: expected one separate heading', check_directory(bad))

    def test_hidden_code_and_comments_do_not_prove_a_heading(self):
        bad = self.guide.replace('## ELIG', '<!-- ## ELIG -->', 1)
        bad += '\n```md\n## ELIG\n```\n'
        self.assertIn('ELIG: expected exactly one heading', check_directory(bad))

    def test_contract_drift_and_relative_link_safety(self):
        data = json.loads((ROOT / 'contracts/directory.json').read_text(encoding='utf-8'))
        data['domains'][0]['authority_url'] = 'https://example.org'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'directory.json').write_text(json.dumps(data), encoding='utf-8')
            self.assertTrue(check_contract(root / 'directory.json'))
            (root / 'guide.md').write_text('[missing](missing.md)\n[escape](../outside.md)', encoding='utf-8')
            self.assertEqual(len(check_local_links(root, ('guide.md',))), 2)

    def test_archive_example_must_match_the_pinned_trace(self):
        bad = self.guide.replace('12 CFR 614.4353; 12 CFR 614.4350(c)', '12 CFR 614.9999; 12 CFR 614.4350(c)', 1)
        self.assertIn('LLIM: missing or stale native citation example', check_examples(bad, ROOT))
        marker = '../authorities/objects/'
        position = self.guide.index(marker)
        bad = self.guide[:position] + '../authorities/objects/' + ('0' * 64) + self.guide[position + len(marker) + 64:]
        self.assertTrue(any('archive links differ' in error for error in check_examples(bad, ROOT)))

    def test_cli_checks_consumer_document(self):
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / 'consumer.md'
            document.write_text(self.guide, encoding='utf-8')
            command = [sys.executable, str(ROOT / 'scripts/check_rdd_docs.py'), '--document', str(document)]
            self.assertEqual(subprocess.run(command, capture_output=True, text=True).returncode, 0)
            document.write_text(self.guide.replace('## ELIG\n', '## Other\n', 1), encoding='utf-8')
            failed = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn('ELIG: expected exactly one heading', failed.stderr)


if __name__ == '__main__':
    unittest.main()
