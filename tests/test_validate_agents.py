import shutil
import tempfile
import unittest
from pathlib import Path
from scripts.validate_agents import ROOT, validate

class TestValidation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / ".codex", self.root / ".codex")
        shutil.copy(ROOT / "AGENTS.md", self.root / "AGENTS.md")

    def role(self, name="qa"):
        return self.root / ".codex/agents" / (name + ".toml")

    def write(self, path, text):
        path.write_text(text, encoding="utf-8")

    def test_valid(self):
        self.assertEqual(validate(self.root), [])

    def test_missing_role(self):
        self.role().unlink()
        self.assertTrue(validate(self.root))

    def test_extra_role(self):
        shutil.copy(self.role(), self.role("extra"))
        self.assertTrue(validate(self.root))

    def test_bad_toml(self):
        self.write(self.role(), "name = [")
        self.assertTrue(validate(self.root))

    def test_empty_description(self):
        self.write(self.role(), 'name="qa"\ndescription=""\ndeveloper_instructions="Do not merge, deploy, publish"')
        self.assertTrue(validate(self.root))

    def test_role_mismatch(self):
        self.write(self.role(), self.role().read_text().replace('name = "qa"', 'name = "frontend"'))
        self.assertTrue(validate(self.root))

    def test_permission_override(self):
        self.write(self.role(), self.role().read_text() + '\nsandbox_mode = "danger-full-access"\n')
        self.assertTrue(validate(self.root))

    def test_unbounded_config(self):
        p = self.root / ".codex/config.toml"
        self.write(p, p.read_text().replace("= 4", "= 99"))
        self.assertTrue(validate(self.root))

    def test_missing_approval(self):
        p = self.root / "AGENTS.md"
        self.write(p, p.read_text().replace("explicit owner approval", "no approval"))
        self.assertTrue(validate(self.root))

    def test_missing_role_reference(self):
        p = self.root / "AGENTS.md"
        self.write(p, p.read_text().replace("`qa`", "qa"))
        self.assertTrue(validate(self.root))

    def test_missing_release_constraint(self):
        self.write(self.role(), self.role().read_text().replace("Do not merge, deploy, publish", "Publish"))
        self.assertTrue(validate(self.root))
