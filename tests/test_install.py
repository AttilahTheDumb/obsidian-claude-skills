import os
from pathlib import Path
import subprocess
import tempfile
import unittest

INSTALL = Path(__file__).resolve().parents[1] / "install.sh"


class Install(unittest.TestCase):
    def test_rerun_preserves_customizations_and_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            vault = home / "Demo & Notes"
            vault.mkdir()
            personal = vault / "CLAUDE.md"
            personal.write_text("synthetic local policy")
            env = dict(os.environ, HOME=tmp, PATH="/usr/bin:/bin")
            def run():
                subprocess.run(["bash", INSTALL, vault], env=env, check=True, capture_output=True)
            run()
            command = home / ".claude/commands/remember.md"
            self.assertIn(str(vault), command.read_text())
            command.write_text("user customization")
            index = vault / "Memory/index.json"
            existing = index.read_bytes()
            run()
            self.assertEqual(command.read_text(), "user customization")
            self.assertEqual(personal.read_text(), "synthetic local policy")
            self.assertEqual(index.read_bytes(), existing)
