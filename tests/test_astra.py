import json
import tempfile
import unittest
from unittest.mock import patch
import runpy
import sys
import subprocess
from pathlib import Path

from evals.bench import fixture
from evals.summary import summarize
from test_vibe import DEMO, execute
from tools.astra import brief


class TestAstra(unittest.TestCase):
    def test_preview(self):
        prompt = execute("tools/astra.py", DEMO / "project.json", "check changes")
        self.assertEqual(prompt.strip(), brief(DEMO / "project.json", "check changes"))
        self.assertIn("GPIO5", prompt)
        self.assertIn("stale", prompt)
        self.assertNotIn("pinInfoMap", prompt)
        self.assertNotIn(str(DEMO), prompt)

    def test_opt_in(self):
        args = ["tools/astra.py", str(DEMO / "project.json"), "explain", "--run"]
        with patch.object(sys, "argv", args), patch.object(subprocess, "run") as run:
            run.return_value.returncode = 0
            with self.assertRaises(SystemExit) as status:
                runpy.run_path(str(Path(__file__).resolve().parents[1] / args[0]), run_name="__main__")
        self.assertEqual(status.exception.code, 0)
        run.assert_called_once()
        command = run.call_args.args[0]
        self.assertIn("gpt-6.3-astra", command)
        self.assertIn("read-only", command)
        self.assertIn("--ephemeral", command)
        self.assertIn("--no-subagents", command)
        self.assertEqual(run.call_args.kwargs["input"], brief(DEMO / "project.json", "explain"))

    def test_bound(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            fixture(root, 1)
            path = root / "pins.json"
            path.write_text(json.dumps({k: "different" for k in json.loads(path.read_text())}))
            prompt = brief(root / "project.json", "test")
            self.assertIn('"truncated":["findings"]', prompt)
        # 240 firmware conflicts, two missing placements and one DNP placement.
            self.assertIn('"findings_total":243', prompt)
            self.assertEqual(prompt.count('"kind":"binding"'), 40)

    def test_gate(self):
        rows = [dict(arm=arm, seed=i, exact=True, commands=1, seconds=t,
                     usage=dict(output_tokens=1, input_tokens=2, cached_input_tokens=1))
                for arm, t in [("v01", 30), ("brief", 10)] for i in range(3)]
        args = (["v01", "brief"], range(3))
        self.assertTrue(summarize(rows, *args)[1])
        rows[-1]["exact"] = False
        self.assertFalse(summarize(rows, *args)[1])
        for bad in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(bad, *args)
