"""Keep versioned documentation navigable without contacting external hosts."""
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "wiki"
LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
PHASES = (
    "00-configuration.md", "05-secrets.md", "01-runbook.md", "04-recovery.md",
    "03-services.md", "06-platform.md", "07-distributed-ai.md", "08-release.md",
)


def markdown_links(path):
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = FENCE.match(line)
        if match:
            char = match.group(1)[0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
            continue
        if fence is None:
            yield from LINK.findall(line)


class WikiContract(unittest.TestCase):
    def test_local_markdown_links_resolve(self):
        paths = [
            ROOT / "README.md", ROOT / "AGENTS.md",
            ROOT / "agents" / "MASTER-PROMPT.md",
            *WIKI.rglob("*.md"), *(ROOT / "docs").rglob("*.md"),
        ]
        for source in paths:
            for target in markdown_links(source):
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                with self.subTest(source=source.relative_to(ROOT), target=target):
                    resolved = (source.parent / unquote(parts.path)).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())

    def test_locale_pages_and_index_order(self):
        for lang, other in (("it", "en"), ("en", "it")):
            folder = WIKI / lang
            links = list(markdown_links(folder / "README.md"))
            self.assertEqual([link for link in links if link in PHASES][:len(PHASES)], list(PHASES))
            self.assertEqual(
                {p.name for p in folder.glob("*.md")},
                {p.name for p in (WIKI / other).glob("*.md")},
            )
            for phase in PHASES:
                with self.subTest(lang=lang, phase=phase):
                    step_links = set(markdown_links(folder / phase))
                    self.assertIn("README.md", step_links)
                    self.assertIn(f"../{other}/{phase}", step_links)
                    index = PHASES.index(phase)
                    if index < len(PHASES) - 1:
                        self.assertIn(PHASES[index + 1], step_links)

    def test_bash_examples_parse_without_execution(self):
        for path in [ROOT / "README.md", ROOT / "AGENTS.md", *WIKI.rglob("*.md")]:
            for block in re.findall(r"```bash\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S):
                with self.subTest(source=path.relative_to(ROOT)):
                    result = subprocess.run(
                        ["bash", "-n"], input=block, text=True, capture_output=True, check=False
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_agent_and_legacy_entrypoints(self):
        for name in ("01-runbook", "02-agents", "03-services", "04-recovery"):
            links = set(markdown_links(WIKI / f"{name}.md"))
            self.assertTrue({f"it/{name}.md", f"en/{name}.md"} <= links)
        self.assertIn("../AGENTS.md", set(markdown_links(ROOT / "agents" / "MASTER-PROMPT.md")))
        self.assertIn("wiki/README.md", set(markdown_links(ROOT / "AGENTS.md")))
        for lang in ("it", "en"):
            links = set(markdown_links(WIKI / lang / "02-agents.md"))
            self.assertTrue({"../../AGENTS.md", "../../agents/MASTER-PROMPT.md"} <= links)


if __name__ == "__main__":
    unittest.main()
