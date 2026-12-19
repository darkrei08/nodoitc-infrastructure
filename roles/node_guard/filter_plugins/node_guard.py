"""Input validation shared by node playbooks."""
import base64
import binascii
import re


def valid_accounts(admin, automation):
    names = (admin, automation)
    return (
        all(isinstance(name, str) and re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", name)
            and name not in {"root", "nobody"} for name in names)
        and admin != automation
    )


def valid_relay_port(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return False
    return bool(re.fullmatch(r"[0-9]{1,5}", str(value))) and 1024 <= int(value) <= 65535


def valid_public_key(value):
    if not isinstance(value, str):
        return False
    # Reject authorized_keys options and malformed SSH wire-format keys.
    match = re.fullmatch(r"ssh-ed25519 ([A-Za-z0-9+/]{68})(?: [^\r\n]*)?\n?", value)
    if not match:
        return False
    try:
        decoded = base64.b64decode(match.group(1), validate=True)
    except binascii.Error:
        return False
    return len(decoded) == 51 and decoded.startswith(b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20")

def safe_automation_adoption(exists, trusted_marker, password_locked):
    return not exists or (trusted_marker and password_locked)


class FilterModule:
    def filters(self):
        return {
            "safe_automation_adoption": safe_automation_adoption,
            "valid_accounts": valid_accounts,
            "valid_relay_port": valid_relay_port,
            "valid_public_key": valid_public_key,
        }
