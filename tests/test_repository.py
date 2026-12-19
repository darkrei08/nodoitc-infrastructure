import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
                continue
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


if __name__ == "__main__":
    unittest.main()
