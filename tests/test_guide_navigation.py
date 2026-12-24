import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GuideNavigationTests(unittest.TestCase):
    def test_english_index_has_roadmap_and_agent_contract_links(self):
        guide = (ROOT / "wiki/en/README.md").read_text(encoding="utf-8")
        links = set(re.findall(r"\]\(([^)]+)\)", guide))
        self.assertIn("## Progressive learning path", guide)
        self.assertIn("../../AGENTS.md", links)
        self.assertIn("../../agents/MASTER-PROMPT.md", links)
        self.assertFalse((ROOT / "wiki/it").exists())

    def test_agent_entry_points_exist(self):
        for path in ("AGENTS.md", "agents/MASTER-PROMPT.md"):
            self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
