import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GuideNavigationTests(unittest.TestCase):
    def test_editions_have_stable_anchors_and_roadmap(self):
        editions = {}
        for language in ("it", "en"):
            guide = (ROOT / "wiki" / language / "README.md").read_text(encoding="utf-8")
            anchors = re.findall(r'<a name="(chapter-\d\d)"></a>', guide)
            self.assertEqual(len(anchors), len(set(anchors)))
            self.assertTrue(anchors)
            self.assertIn('name="learning-path"', guide)
            for marker in ("../../AGENTS.md", "../../agents/MASTER-PROMPT.md"):
                self.assertIn(marker, guide, f"{language}: missing {marker}")
            links = re.findall(r'\]\(#(chapter-\d\d)\)', guide)
            self.assertTrue(set(links) <= set(anchors), f"{language}: unresolved chapter links")
            editions[language] = anchors
        self.assertTrue(set(editions["it"]) <= set(editions["en"]))

    def test_agent_entry_points_exist(self):
        for path in ("AGENTS.md", "agents/MASTER-PROMPT.md"):
            self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
