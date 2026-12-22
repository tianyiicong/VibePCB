"""Opt-in Codex benchmark. Only synthetic task inputs are staged."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = "e629df181cf271154daa41d39f919c4d1196cd38"
MODEL = "gpt-6.3-astra"
ARMS = ("native", "v01", "v02")
TASK = """Work only in this directory, offline, read-only. No other skills, source trees or agents.
Audit project.json. The board and previous files are exported netlists, use props.Designator + pinInfoMap number/net. Firmware maps pin IDs to configured nets. BOM includes DNP. Report status is stale if board_sha256 differs from the current board file bytes. Required reports may be missing.
Return only JSON with exactly these fields:
changes: sorted list of changed pin IDs including additions/removals
bindings: sorted list of pin IDs conflicting with firmware
missing: sorted BOM references missing from placements after excluding DNP
extra: sorted unexpected or DNP placements
checks: object mapping every required report to pass/fail/missing/stale
physical_verified: boolean based only on physical evidence.
Do not infer electrical safety or order anything."""


def write(path, obj):
    path.write_bytes(json.dumps(obj, sort_keys=True).encode())


def fixture(folder, seed):
    rng = random.Random(seed)
    refs = [f"R{i}" for i in range(1, 241)]
    a, b, c, d, e, f, g = rng.sample(refs, 7)
    parts = {str(i): dict(props=dict(Designator=r), pinInfoMap={
        "1": dict(number="1", net=f"SIG{i}"), "2": dict(number="2", net="GND")})
        for i, r in enumerate(refs)}
    write(folder / "prev.json", dict(components=parts))
    bindings = {r + ".1": "SIG" + str(i) for i, r in enumerate(refs)}
    clean = seed in (2, 5)
    for ref in [a] if clean else [a, b]:
        parts[str(refs.index(ref))]["pinInfoMap"]["1"]["net"] = "GPIO-" + ref
    bindings[a + ".1"] = "GPIO-" + a
    if not clean:
        bindings[c + ".1"] = "GPIO-X"
    write(folder / "board.json", dict(components=parts))
    write(folder / "pins.json", bindings)
    write(folder / "assembly.json", dict(bom=refs, dnp=[d, e],
          placements=[r for r in refs if r not in ([d, e] if clean else [d, f, g])]))
    h = hashlib.sha256((folder / "board.json").read_bytes()).hexdigest()
    old = hashlib.sha256((folder / "prev.json").read_bytes()).hexdigest()
    checks = dict(erc=dict(status="pass", board_sha256=h),
                  drc=dict(status="pass", board_sha256=h if clean else old))
    if seed not in (1, 4):
        checks["fit"] = dict(status="pass" if clean else "fail", board_sha256=h)
    write(folder / "checks.json", checks)
    write(folder / "project.json", dict(schema=1, revision=f"B{seed}", previous="prev.json",
          board="board.json", firmware="pins.json", assembly="assembly.json",
          required=["erc", "drc", "fit"], checks="checks.json"))
    return dict(changes=sorted(r + ".1" for r in ([a] if clean else [a, b])),
                bindings=[] if clean else sorted([b + ".1", c + ".1"]),
                missing=[] if clean else sorted([f, g]), extra=[] if clean else [e],
                checks=dict(erc="pass", drc="pass" if clean else "stale",
                            fit={1: "missing", 2: "pass", 3: "fail"}[(seed-1)%3+1]),
                physical_verified=False)


def run(arm, seed, directory):
    expected = fixture(directory, seed)
    prompt = TASK
    if arm not in ("native", "brief"):
        with tempfile.TemporaryDirectory() as staging:
            src = ROOT
            if arm == "v01":
                src = Path(staging)
                archive = subprocess.check_output(["git", "archive", BASE], cwd=ROOT)
                subprocess.run(["tar", "-xf", "-", "-C", staging], input=archive, check=True)
            subprocess.run([sys.executable, str(src / "vibepcb.py"), "install", "--target",
                            str(directory / "skills")], check=True, capture_output=True)
        prompt = "Apply the local workflow in skills/pcb/SKILL.md. " + prompt
    disabled = "skills.config=[" + ",".join("{path=" + json.dumps(str(p)) + ",enabled=false}"
        for p in (Path.home()/".codex/skills").glob("pcb*/SKILL.md")) + "]"
    command = ["codex", "exec", "--ignore-user-config", "--no-subagents", "--ephemeral",
               "--skip-git-repo-check", "-s", "read-only", "-m", MODEL, "-c", disabled,
               "-c", 'model_reasoning_effort="medium"', "--json", prompt]
    start = time.monotonic()
    if arm == "brief":
        sys.path.insert(0, str(ROOT))
        from tools.astra import brief
        command[-1] = brief(directory / "project.json", TASK)
    p = subprocess.run(command, cwd=directory, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, timeout=240)
    events = [json.loads(line) for line in p.stdout.splitlines()]
    if p.returncode or not events or events[-1]["type"] != "turn.completed":
        raise RuntimeError("Codex failed or incomplete; no score")
    items = [event["item"] for event in events if event["type"] == "item.completed"]
    answer = next((i["text"] for i in reversed(items) if i["type"] == "agent_message"), "")
    try:
        obj = json.loads(answer)
    except ValueError:
        obj = {}
    if not isinstance(obj, dict):
        obj = {}
    failed = [k for k in expected if json.dumps(obj.get(k), sort_keys=True) !=
              json.dumps(expected[k], sort_keys=True)]
    commands = [i.get("command", "") for i in items if i["type"] == "command_execution"]
    return dict(seed=seed, arm=arm, seconds=round(time.monotonic()-start, 2),
                usage=events[-1]["usage"], commands=len(commands), failed=failed,
                exact=not failed and set(obj) == set(expected),
                board_cli=any("board.py" in cmd for cmd in commands))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True, help="New JSONL results file. Uses Codex quota.")
    parser.add_argument("--followup", action="store_true", help="Evaluate the precompiled brief on new seeds")
    args = parser.parse_args()
    if args.followup:
        ARMS = ("native", "v01", "brief")
    with args.run.open("x") as stream:
        for seed in ((4, 5, 6) if args.followup else (1, 2, 3)):
            for i in range(3):
                arm = ARMS[(i + seed - 1) % 3]
                with tempfile.TemporaryDirectory() as tmp:
                    row = run(arm, seed, Path(tmp))
                    print(json.dumps(row), file=stream, flush=True)
                    print(row, flush=True)
