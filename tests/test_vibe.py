import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples/esp32-led"
TOOL = ROOT / "skills/pcb-tools/scripts/inspect_board.py"


def execute(*args, fail=False):
    p = subprocess.run([sys.executable, *args], cwd=ROOT, text=True, capture_output=True)
    if bool(p.returncode) != fail:
        raise AssertionError((p.returncode, p.stderr))
    return p.stdout


class TestVibe(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / "test skills"

    def manage(self, action, **kw):
        execute("vibepcb.py", action, "--target", self.target, **kw)

    def test_lifecycle(self):
        self.manage("install")
        self.assertEqual(len(list(self.target.glob("*/SKILL.md"))), 13)
        for path in self.target.glob("*/SKILL.md"):
            self.assertIn("name: " + path.parent.name + "\n", path.read_text(encoding="utf8"))
            self.assertTrue((path.parent / "LICENSE").is_file())
        self.manage("update")
        script = self.target / TOOL.relative_to(ROOT / "skills")
        self.assertEqual(json.loads(execute(script, DEMO / "a.json"))["netlist"]["pins"], 7)
        other = self.target / "unrelated"
        other.touch()
        self.manage("uninstall")
        self.assertEqual(list(self.target.iterdir()), [other])

    def test_collision(self):
        (self.target / "pcb-tools").mkdir(parents=True)
        self.manage("install", fail=True)
        self.assertFalse((self.target / "pcb").exists())
        self.manage("uninstall", fail=True)

    def test_local_changes(self):
        self.manage("install")
        f = self.target / "pcb-tools/notes"
        f.touch()
        for action in ("update", "uninstall"):
            self.manage(action, fail=True)
            self.assertTrue(f.exists())

    def test_comparison(self):
        result = json.loads(execute(TOOL, DEMO / "a.json", "--compare", DEMO / "b.json"))
        self.assertEqual(result["changes"], {"R1.1": ["GPIO4", "GPIO5"]})

    def test_folder(self):
        self.target.mkdir()
        (self.target / "one.eprj3").touch()
        execute(TOOL, self.target, "--pins", fail=True)
        (self.target / "原理图网表.json").write_bytes((DEMO / "a.json").read_bytes())
        execute(TOOL, self.target, "--pins")
        (self.target / "two.eprj3").touch()
        execute(TOOL, self.target, fail=True)

    def test_bad_export(self):
        for data in ("{", "{}", '{"components":{}}'):
            self.target.write_text(data)
            execute(TOOL, self.target, fail=True)

    def test_doctor(self):
        self.assertIn("lceda_candidate", json.loads(execute("vibepcb.py", "doctor")))
