"""CLI checks using temporary files and mocked credentials and API responses."""
import argparse
import contextlib
import io
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from porkbun_cli import cli, interactive


@unittest.skipUnless(os.name == "posix", "POSIX file permissions required")
class CLITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.output = self.directory / "certificate"
        self.key = self.output.with_suffix(".key")
        self.bundle = {"certificatechain": "test certificate", "privatekey": "test key"}
        self.api = Mock()
        self.api.ssl_retrieve.return_value = self.bundle
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def test_configuration_uses_hidden_prompts_and_private_file(self):
        directory = self.directory / "config"
        config = directory / "config.json"
        with patch.object(cli, "CONFIG_DIR", str(directory)), \
                patch.object(cli, "CONFIG_FILE", str(config)), \
                patch.object(cli.getpass, "getpass", side_effect=[" test-key ", " test-secret "]) as prompt:
            cli.cmd_configure(argparse.Namespace())
        self.assertEqual(prompt.call_count, 2)
        self.assertEqual(json.loads(config.read_text()),
                         {"apikey": "test-key", "secretapikey": "test-secret"})
        self.assertEqual(stat.S_IMODE(config.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)

    def test_cli_export_restricts_existing_private_key(self):
        self.key.write_text("old key with a longer value")
        self.key.chmod(0o666)
        with patch.object(cli, "PorkbunAPI", return_value=self.api):
            cli.cmd_domain_ssl(argparse.Namespace(domain="example.com", output=str(self.output)))
        self.assertEqual(self.key.read_text(), "test key")
        self.assertEqual(stat.S_IMODE(self.key.stat().st_mode), 0o600)

    def test_interactive_export_creates_private_key(self):
        self.api.domain_list.return_value = {"domains": []}
        prompts = Mock()
        prompts.select.return_value.ask.side_effect = ["Get SSL certificate", "Back"]
        prompts.text.return_value.ask.side_effect = ["example.com", str(self.output)]
        with patch.object(interactive, "questionary", prompts):
            interactive.interactive_domains(self.api)
        self.assertEqual(self.key.read_text(), "test key")
        self.assertEqual(stat.S_IMODE(self.key.stat().st_mode), 0o600)

    def test_help_needs_no_credentials_or_api_calls(self):
        for arguments in (["--help"], ["dns", "create", "--help"], ["domain", "--help"]):
            with self.subTest(arguments=arguments), \
                    patch("sys.argv", ["porkbun"] + arguments), \
                    patch.object(cli, "PorkbunAPI") as api:
                with self.assertRaises(SystemExit) as result:
                    cli.main()
                self.assertEqual(result.exception.code, 0)
                api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
