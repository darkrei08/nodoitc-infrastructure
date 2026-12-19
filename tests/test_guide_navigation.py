import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GuideNavigationTests(unittest.TestCase):
    def test_editions_have_matching_chapters_and_roadmap(self):
        chapters = []
        for language in ("it", "en"):
            guide = (ROOT / "wiki" / language / "README.md").read_text(encoding="utf-8")
            anchors = re.findall(r'<a name="(chapter-\d\d)"></a>', guide)
            self.assertEqual(len(anchors), len(set(anchors)))
            self.assertTrue(anchors)
            for marker in ('name="learning-path"', "../../AGENTS.md", "../../agents/MASTER-PROMPT.md"):
                self.assertTrue(marker in guide, f"{language}: missing {marker}")
            links = re.findall(r'\]\(#(chapter-\d\d)\)', guide)
            self.assertTrue(set(links) <= set(anchors), f"{language}: unresolved chapter links")
            chapters.append(anchors)
        self.assertEqual(*chapters)

    def test_agent_entry_points_exist(self):
        for path in ("AGENTS.md", "agents/MASTER-PROMPT.md"):
            self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
