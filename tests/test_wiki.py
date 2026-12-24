"""Keep versioned documentation navigable without contacting external hosts."""
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")


def markdown_links(path):
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            char = match.group(1)[0]
            fence = None if fence == char else char if fence is None else fence
            continue
        if fence is None:
            yield from LINK.findall(line)


class WikiContract(unittest.TestCase):
    def test_local_markdown_links_resolve(self):
        paths = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "agents" / "MASTER-PROMPT.md"]
        paths += list((ROOT / "wiki").rglob("*.md")) + list((ROOT / "docs").rglob("*.md"))
        for source in paths:
            for target in markdown_links(source):
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                with self.subTest(source=source.relative_to(ROOT), target=target):
                    resolved = (source.parent / unquote(parts.path)).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())

    def test_english_guide_is_canonical_and_has_progressive_order(self):
        guide = (ROOT / "wiki/en/README.md").read_text(encoding="utf-8")
        anchors = re.findall(r'<a name="(chapter-\d\d)"></a>', guide)
        self.assertIn("name=\"learning-path\"", guide)
        self.assertIn("chapter-21", guide)
        self.assertEqual(len(anchors), len(set(anchors)))
        self.assertEqual(anchors, sorted(anchors, key=lambda value: int(value[-2:])))
        self.assertTrue((ROOT / "wiki/en/21-external-solutions.md").exists())

    def test_legacy_entrypoints_and_agent_contract(self):
        for path in ("wiki/it/README.md", "wiki/it/00-configuration.md", "wiki/en/00-configuration.md"):
            self.assertTrue((ROOT / path).exists())
        prompt_links = set(markdown_links(ROOT / "agents/MASTER-PROMPT.md"))
        prompt_text = (ROOT / "agents/MASTER-PROMPT.md").read_text(encoding="utf-8")
        self.assertTrue("../AGENTS.md" in prompt_links or "../AGENTS.md" in prompt_text)
        self.assertIn("wiki/README.md", set(markdown_links(ROOT / "AGENTS.md")))

    def test_bash_examples_parse_without_execution(self):
        for path in [ROOT / "README.md", ROOT / "AGENTS.md", *(ROOT / "wiki").rglob("*.md")]:
            text = path.read_text(encoding="utf-8")
            for block in re.findall(r"```bash\r?\n(.*?)\r?\n```", text, re.S):
                with self.subTest(source=path.relative_to(ROOT)):
                    result = subprocess.run(["bash", "-n"], input=block, text=True, encoding="utf-8", errors="replace", capture_output=True, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
