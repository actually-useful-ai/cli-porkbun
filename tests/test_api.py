"""Offline API and private-file regression tests."""
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from porkbun_cli.api import API_BASE, PorkbunAPI, private_file_opener


class APITests(unittest.TestCase):
    def setUp(self):
        self.api = PorkbunAPI("test-key", "test-secret")
        patcher = patch("porkbun_cli.api.requests.post")
        self.post = patcher.start()
        self.addCleanup(patcher.stop)
        self.post.return_value.json.return_value = {"status": "SUCCESS"}

    def test_auth_payload_and_timeout(self):
        self.api.dns_create("example.com", "A", "192.0.2.1", name="www", ttl=600)
        self.post.assert_called_once_with(
            f"{API_BASE}/dns/create/example.com",
            json={"apikey": "test-key", "secretapikey": "test-secret", "type": "A",
                  "content": "192.0.2.1", "name": "www", "ttl": "600"},
            timeout=30,
        )

    def test_api_error(self):
        self.post.return_value.json.return_value = {
            "status": "ERROR", "message": "Access denied"
        }
        with self.assertRaisesRegex(Exception, "Access denied"):
            self.api.ping()

    def test_timeout_error(self):
        self.post.side_effect = requests.exceptions.Timeout("test timeout")
        with self.assertRaisesRegex(Exception, "Request timed out"):
            self.api.ping()

    def test_connection_error(self):
        self.post.side_effect = requests.exceptions.ConnectionError("test failure")
        with self.assertRaisesRegex(Exception, "Connection error"):
            self.api.ping()

    def test_missing_credentials_do_not_send_request(self):
        self.api.api_key = None
        with self.assertRaisesRegex(ValueError, "required"):
            self.api.ping()
        self.post.assert_not_called()

    def test_non_json_response(self):
        self.post.return_value.json.side_effect = ValueError("invalid JSON")
        with self.assertRaisesRegex(Exception, "Non-JSON response from ping"):
            self.api.ping()


@unittest.skipUnless(os.name == "posix", "POSIX file permissions required")
class PrivateFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.key"

    def test_new_file_is_private_from_creation(self):
        real_open = os.open
        modes = []

        def observe_open(*args, **kwargs):
            fd = real_open(*args, **kwargs)
            modes.append(stat.S_IMODE(os.fstat(fd).st_mode))
            return fd

        old_umask = os.umask(0)
        try:
            with patch("porkbun_cli.api.os.open", side_effect=observe_open):
                with open(self.path, "w", opener=private_file_opener) as stream:
                    stream.write("test private key")
        finally:
            os.umask(old_umask)
        self.assertEqual(modes, [0o600])
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_existing_file_is_restricted_before_truncation(self):
        self.path.write_text("old private key with a longer value")
        self.path.chmod(0o666)
        real_truncate = os.ftruncate

        def observe_truncate(fd, length):
            self.assertEqual(stat.S_IMODE(os.fstat(fd).st_mode), 0o600)
            real_truncate(fd, length)

        with patch("porkbun_cli.api.os.ftruncate", side_effect=observe_truncate):
            with open(self.path, "w", opener=private_file_opener) as stream:
                stream.write("new key")
        self.assertEqual(self.path.read_text(), "new key")
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    @unittest.skipUnless(hasattr(os, "O_NOFOLLOW"), "O_NOFOLLOW required")
    def test_symlink_is_rejected(self):
        target = self.path.with_suffix(".target")
        target.write_text("unchanged")
        self.path.symlink_to(target)
        with self.assertRaises(OSError):
            with open(self.path, "w", opener=private_file_opener):
                self.fail("Opened a symlink")
        self.assertEqual(target.read_text(), "unchanged")


if __name__ == "__main__":
    unittest.main()
