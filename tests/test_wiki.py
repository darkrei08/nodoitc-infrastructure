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


def bash_blocks(text):
    pattern = r"(?ms)^[ \t]*(`{3,}|~{3,})bash[ \t]*\r?\n(.*?)^[ \t]*\1[ \t]*$"
    return [block for _, block in re.findall(pattern, text)]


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

    def test_readme_learning_path_bookmark_is_preserved(self):
        root_links = set(markdown_links(ROOT / "README.md"))
        self.assertIn("wiki/en/README.md#learning-path", root_links)
        guide = (ROOT / "wiki/en/README.md").read_text(encoding="utf-8")
        self.assertIn('<a name="learning-path"></a>', guide)

    def test_english_index_links_to_focused_topic_pages(self):
        guide = (ROOT / "wiki/en/README.md").read_text(encoding="utf-8")
        topics = (
            "00-configuration.md", "01-runbook.md", "02-agents.md", "03-services.md",
            "04-recovery.md", "05-secrets.md", "06-platform.md", "07-architecture.md",
            "08-proxmox-zot.md", "09-tailscale.md", "10-ssh.md", "11-users.md",
            "12-komodo.md", "13-firewall-sysctl.md", "14-network-options.md",
            "15-linux-users.md", "16-ssh-keys.md", "17-dockhand.md", "18-docker-user.md",
            "19-optional-agents.md", "20-release.md", "21-external-solutions.md",
        )
        self.assertIn("## Progressive learning path", guide)
        self.assertLess(len(guide.splitlines()), 120)
        self.assertNotIn('<a name="chapter-', guide)
        for topic in topics:
            with self.subTest(topic=topic):
                self.assertTrue((ROOT / "wiki/en" / topic).is_file())
                self.assertIn(topic, guide)

    def test_italian_guide_is_removed_and_english_entrypoints_are_live(self):
        self.assertFalse((ROOT / "wiki/it").exists())
        index = (ROOT / "wiki/README.md").read_text(encoding="utf-8")
        self.assertIn("en/README.md", set(markdown_links(ROOT / "wiki/README.md")))
        self.assertNotIn("Italian", index)
        for path in ("wiki/en/00-configuration.md", "wiki/en/01-runbook.md", "wiki/en/02-agents.md"):
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertNotIn("Page moved", text)
        prompt_links = set(markdown_links(ROOT / "agents/MASTER-PROMPT.md"))
        prompt_text = (ROOT / "agents/MASTER-PROMPT.md").read_text(encoding="utf-8")
        self.assertTrue("../AGENTS.md" in prompt_links or "../AGENTS.md" in prompt_text)
        self.assertIn("wiki/README.md", set(markdown_links(ROOT / "AGENTS.md")))

    def test_distributed_ai_links_to_canonical_release_topic(self):
        links = set(markdown_links(ROOT / "wiki/en/07-distributed-ai.md"))
        self.assertIn("20-release.md", links)
        self.assertNotIn("08-release.md", links)
        legacy_links = set(markdown_links(ROOT / "wiki/en/08-release.md"))
        self.assertIn("20-release.md", legacy_links)

    def test_runbook_uses_initial_configuration_page(self):
        runbook = (ROOT / "wiki/en/01-runbook.md").read_text(encoding="utf-8")
        config = (ROOT / "wiki/en/00-configuration.md").read_text(encoding="utf-8")
        self.assertIn("00-configuration.md", set(markdown_links(ROOT / "wiki/en/01-runbook.md")))
        self.assertIn("cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml", runbook)
        self.assertIn("cp -n inventory/hosts.yml inventory/hosts.local.yml", runbook)
        self.assertIn("cp -n ~/.ssh/nodoitc-admin.pub keys/admin.pub", runbook)
        self.assertIn("cp -n ~/.ssh/nodoitc-automation.pub keys/automation.pub", runbook)
        self.assertNotIn("gh repo clone", runbook)
        self.assertNotIn("gh auth login", runbook)
        self.assertIn("python3-venv", config)

    def test_services_delegates_platform_commands_to_platform_page(self):
        services = (ROOT / "wiki/en/03-services.md").read_text(encoding="utf-8")
        platform = (ROOT / "wiki/en/06-platform.md").read_text(encoding="utf-8")
        self.assertIn("06-platform.md", set(markdown_links(ROOT / "wiki/en/03-services.md")))
        for command in ("playbooks/platform-compose.yml", "playbooks/k3s-single.yml"):
            with self.subTest(command=command):
                self.assertNotIn(command, services)
                self.assertIn(command, platform)
        self.assertIn("playbooks/argocd.yml", platform)

    def test_bash_code_blocks_accept_tilde_fences(self):
        text = """~~~bash
printf 'tilde'
~~~
```bash
printf 'backtick'
```"""
        self.assertEqual(["printf 'tilde'\n", "printf 'backtick'\n"], bash_blocks(text))

    def test_bash_examples_parse_without_execution(self):
        for path in [ROOT / "README.md", ROOT / "AGENTS.md", *(ROOT / "wiki").rglob("*.md")]:
            text = path.read_text(encoding="utf-8")
            for block in bash_blocks(text):
                with self.subTest(source=path.relative_to(ROOT)):
                    result = subprocess.run(["bash", "-n"], input=block, text=True, encoding="utf-8", errors="replace", capture_output=True, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
