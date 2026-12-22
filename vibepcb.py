"""Manage VibePCB skills with a user-local ownership manifest."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

VERSION = "0.2.0-alpha"
ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills"
NAMES = ["pcb"] + ["pcb-" + s for s in
                   "compact cost debug design factory-test gpio industrial layout preflight release review tools".split()]


def snapshot(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"Expected a real directory: {folder}")
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Refusing symbolic link: {path}")
        key = path.relative_to(folder).as_posix()
        if path.is_dir():
            result[key] = None
        elif path.is_file():
            result[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        else:
            raise ValueError(f"Unexpected file: {path}")
    return result


def manage(action, target):
    target = target.expanduser().resolve()
    if target == SOURCE or SOURCE in target.parents:
        raise ValueError("Choose a target outside the source skills")
    manifest = target / ".vibepcb.json"
    if manifest.is_symlink():
        raise ValueError("Refusing symlink manifest")
    if action == "install":
        if manifest.exists():
            raise ValueError("Already installed. Use update.")
        for name in NAMES:
            if os.path.lexists(target / name):
                raise ValueError(f"Existing skill: {name}. Use a separate --target.")
    else:
        previous = json.loads(manifest.read_text(encoding="utf-8"))["skills"]
        if set(previous) != set(NAMES):
            raise ValueError("Unexpected manifest")
        for name in NAMES:
            if snapshot(target / name) != previous[name]:
                raise ValueError(f"Local changes in {name}. Back up and reconcile first.")
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target, prefix=".vibepcb-") as work:
        new = Path(work) / "new"
        old = Path(work) / "old"
        old.mkdir()
        if action != "uninstall":
            files = {}
            for name in NAMES:
                dest = new / name
                for rel in ["SKILL.md", "agents/openai.yaml"] + (
                        ["scripts/doctor.py", "scripts/inspect_board.py", "scripts/board.py"] if name == "pcb-tools" else []):
                    (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(SOURCE / name / rel, dest / rel)
                if name == "pcb-tools":
                    shutil.copyfile(ROOT / "profiles/gpt-6.3-astra.md", dest / "gpt-6.3-astra.md")
                shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
                files[name] = snapshot(dest)
            (new / manifest.name).write_text(json.dumps(dict(version=VERSION, skills=files)), encoding="utf-8")
        moved = []
        try:
            for name in NAMES + [manifest.name]:
                if action != "install":
                    (target / name).rename(old / name)
                    moved.append((old / name, target / name))
                if action != "uninstall":
                    (new / name).rename(target / name)
                    moved.append((target / name, new / name))
        except OSError:
            for src, dst in reversed(moved):
                src.rename(dst)
            raise
    print(f"{action}: {len(NAMES)} skills at {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("action", choices=["install", "update", "uninstall", "doctor"])
    home = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
    parser.add_argument("--target", type=Path, default=home / "skills")
    args = parser.parse_args()
    if args.action == "doctor":
        import runpy
        runpy.run_path(str(SOURCE / "pcb-tools/scripts/doctor.py"), run_name="__main__")
    else:
        try:
            manage(args.action, args.target)
        except (OSError, ValueError, TypeError, KeyError) as error:
            sys.exit(f"VibePCB: {error}")
