import unittest
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def repository_files(root):
    ignored = {".git", ".venv", ".ansible", ".cache", "__pycache__"}
    for directory, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in ignored]
        for name in files:
            yield Path(directory) / name


def assert_no_private_keys(path, content):
    markers = tuple("-----BEGIN " + kind + "PRIVATE KEY-----"
                    for kind in ("OPENSSH ", "RSA ", ""))
    if any(marker in content for marker in markers):
        raise AssertionError(f"Private key material detected in {path}")


class RepositoryContract(unittest.TestCase):
    def test_quality_gate_exists(self):
        self.assertTrue((ROOT / ".github/workflows/validate.yml").is_file())
        self.assertTrue((ROOT / "scripts/verify.sh").is_file())

    def test_private_key_material_is_not_committed(self):
        for path in repository_files(ROOT):
            if path.suffix in {".pyc"}:
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            assert_no_private_keys(path, content)

    def test_key_detection_does_not_disclose_contents(self):
        secret = "-----BEGIN " + "PRIVATE KEY-----\nSYNTHETIC_SECRET"
        with self.assertRaises(AssertionError) as error:
            assert_no_private_keys("example", secret)
        self.assertNotIn("SYNTHETIC_SECRET", str(error.exception))

    def test_dependency_environments_are_not_scanned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".venv").mkdir()
            (root / ".venv" / "dependency.py").touch()
            (root / "source.py").touch()
            self.assertEqual(list(repository_files(root)), [root / "source.py"])


if __name__ == "__main__":
    unittest.main()
