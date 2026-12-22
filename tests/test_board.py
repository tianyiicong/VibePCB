import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from test_vibe import DEMO, ROOT, execute
from evals.bench import fixture

CLI = ROOT / "skills/pcb-tools/scripts/board.py"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project = shutil.copytree(DEMO, self.root / "demo") / "project.json"

    def modify(self, name, **updates):
        path = self.project.parent / name
        obj = json.loads(path.read_text())
        obj.update(updates)
        path.write_text(json.dumps(obj))

    def test_evidence(self):
        obj = json.loads(execute(CLI, "audit", self.project))
        self.assertEqual(obj["checks"], {"erc": "pass", "drc": "stale", "bench": "missing"})
        self.assertEqual(obj["changes"], {"R1.1": ["GPIO4", "GPIO5"]})
        self.assertEqual([(r["kind"], r["key"]) for r in obj["findings"]],
                         [("binding", "R1.1"), ("missing", "D1")])
        self.assertEqual(obj["sha256"]["board"], hashlib.sha256((DEMO / "b.json").read_bytes()).hexdigest())

    def test_query(self):
        obj = json.loads(execute(CLI, "context", self.project))
        self.assertNotIn("changes", obj)
        self.assertEqual(obj["findings_count"], 2)
        self.assertEqual(json.loads(execute(CLI, "component", self.project, "R1"))["pins"],
                         {"R1.1": "GPIO5", "R1.2": "LED_A"})
        self.assertEqual(json.loads(execute(CLI, "net", self.project, "GPIO5"))["pins"],
                         {"U1.5": "GPIO5", "R1.1": "GPIO5"})
        execute(CLI, "net", self.project, "NO_SUCH_NET", fail=True)

    def test_snapshot(self):
        snapshot = self.root / "snap.json"
        execute(CLI, "record", self.project, snapshot)
        execute(CLI, "record", self.project, snapshot, fail=True)
        execute(CLI, "verify", self.project, snapshot)
        self.modify("project.json", revision="Other")
        execute(CLI, "verify", self.project, snapshot, fail=True)

    def test_escape_directory(self):
        (self.root / "other.json").write_bytes((DEMO / "b.json").read_bytes())
        self.modify("project.json", board="../other.json")
        execute(CLI, "audit", self.project, fail=True)

    def test_report(self):
        self.modify("project.json", revision="<script>test</script>")
        self.modify("envelopes.json", revision="<script>test</script>")
        output = self.root / "report.html"
        command = ("tools/report.py", self.project, DEMO / "project.json", "-o", output)
        execute(*command)
        html = output.read_text(encoding="utf8")
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertEqual(html.count("<article>"), 2)
        self.assertEqual(html.count("<svg "), 2)
        execute(*command, fail=True)

    def test_preview_bounds(self):
        self.modify("envelopes.json", top_mm={"U1": [1, 1, 200, 100]})
        out = self.root / "preview.html"
        execute("tools/report.py", self.project, "-o", out, fail=True)
        self.assertFalse(out.exists())

    def test_invalid_inputs(self):
        self.modify("checks.json", erc={"status": "maybe"})
        execute(CLI, "audit", self.project, fail=True)
        self.modify("checks.json", erc={"status": "unknown"})
        self.modify("assembly.json", placements=["D1", "D1"])
        execute(CLI, "audit", self.project, fail=True)

    def test_benchmark_oracle(self):
        for seed in range(1, 7):
            expected = fixture(self.root, seed)
            obj = json.loads(execute(CLI, "audit", self.root / "project.json"))
            self.assertEqual(obj["checks"], expected["checks"])
            self.assertEqual(sorted(obj["changes"]), expected["changes"])
            for field, kind in [("bindings", "binding"), ("missing", "missing"), ("extra", "extra")]:
                self.assertEqual(sorted(f["key"] for f in obj["findings"] if f["kind"] == kind),
                                 expected[field])

    def test_installed(self):
        dest = self.root / "installed"
        execute("vibepcb.py", "install", "--target", dest)
        execute(dest / "pcb-tools/scripts/board.py", "audit", self.project)
        self.assertEqual((dest / "pcb-tools/gpt-6.3-astra.md").read_bytes(),
                         (ROOT / "profiles/gpt-6.3-astra.md").read_bytes())
