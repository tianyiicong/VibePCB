"""Locate tools without launching applications or reading credentials."""
import json
import os
import platform
import shutil
import sys
from pathlib import Path


def locate():
    override = os.environ.get("LCEDA_CLI")
    if override:
        paths = [Path(override).expanduser()]
    else:
        paths = [Path(p) for name in ("LCEDA-Pro", "lceda-pro", "easyeda-pro")
                 if (p := shutil.which(name))]
        for base in (Path("/Applications"), Path.home() / "Applications"):
            paths.extend(base.glob("*EDA*.app/Contents/MacOS/LCEDA-Pro"))
        for key in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
            if os.environ.get(key):
                for base in (Path(os.environ[key]), Path(os.environ[key]) / "Programs"):
                    paths.extend(base.glob("*EDA*/LCEDA-Pro.exe"))
    return next((str(p.resolve()) for p in paths if p.is_file() and os.access(p, os.X_OK)), None)


if __name__ == "__main__":
    print(json.dumps(dict(os=platform.system(), python=sys.version.split()[0],
                          codex=shutil.which("codex"), idf=shutil.which("idf.py"),
                          lceda_candidate=locate(), cli_execution="not tested",
                          mcp="check LCEDA_Pro_help and session.list in Codex"),
                     ensure_ascii=False, indent=2))
