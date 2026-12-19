import base64
import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "filter_plugins" / "node_guard.py"
spec = importlib.util.spec_from_file_location("node_guard", path)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class NodeGuardTests(unittest.TestCase):
    def test_accounts_reject_root_injection_and_duplicates(self):
        for names in [("root", "ansible"), ("holo", "holo"), ("holo", "x;id"), ("", "ansible")]:
            self.assertFalse(guard.valid_accounts(*names))
        self.assertTrue(guard.valid_accounts("holo", "ansible"))

    def test_port_rejects_non_integer_and_out_of_range(self):
        for port in [True, "40000x", 0, 1023, 65536, 1.5]:
            self.assertFalse(guard.valid_relay_port(port))
        self.assertTrue(guard.valid_relay_port(40000))
        self.assertTrue(guard.valid_relay_port("40000"))

    def test_existing_automation_requires_trusted_marker_and_locked_password(self):
        self.assertTrue(guard.safe_automation_adoption(False, False, False))
        self.assertTrue(guard.safe_automation_adoption(True, True, True))
        self.assertFalse(guard.safe_automation_adoption(True, False, True))
        self.assertFalse(guard.safe_automation_adoption(True, True, False))

    def test_key_rejects_multiple_lines_and_options(self):
        key = "ssh-ed25519 " + base64.b64encode(b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20" + bytes(32)).decode()
        self.assertTrue(guard.valid_public_key(key))
        for value in [key + "\n" + key, "command=foo " + key, "ssh-rsa AAAA", "ssh-ed25519 " + "A" * 68]:
            self.assertFalse(guard.valid_public_key(value))


if __name__ == "__main__":
    unittest.main()
