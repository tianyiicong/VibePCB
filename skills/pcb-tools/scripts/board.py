"""Offline project queries. Only 'record' writes, to a new evidence file."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from inspect_board import read


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    check(isinstance(obj, dict), f"Expected an object in {path.name}")
    return obj


def child(root, name):
    path = (root / name).resolve()
    check(root in path.parents and path.is_file(), f"Invalid project input: {name}")
    return path


def audit(project):
    root = project.parent.resolve()
    spec = load(project)
    check(spec["schema"] == 1 and isinstance(spec["revision"], str)
          and spec["revision"].strip(), "Missing revision or unsupported schema")
    files = {"manifest": project}
    for key in ("board", "previous", "firmware", "assembly", "checks"):
        if key in spec:
            files[key] = child(root, spec[key])
    hashes = {k: digest(p) for k, p in files.items()}
    info, pins = read(files["board"])
    check(pins and files["board"].suffix.lower() == ".json", "Expected exported JSON")
    result = dict(revision=spec["revision"], summary=info["netlist"], sha256=hashes,
                  goals=spec.get("goals", []), constraints=spec.get("constraints", {}),
                  decisions=spec.get("decisions", []), findings=[], changes={})
    if "previous" in files:
        _, old = read(files["previous"])
        check(old, "Missing previous netlist")
        result["changes"] = {k: [old.get(k), pins.get(k)] for k in sorted(old.keys() | pins.keys())
                             if old.get(k) != pins.get(k)}
    if "firmware" in files:
        bindings = load(files["firmware"])
        check(bindings, "Empty firmware map")
        for pin, net in sorted(bindings.items()):
            check(isinstance(net, str) and net.strip(), "Empty firmware binding")
            if pins.get(pin) != net:
                result["findings"].append(dict(kind="binding", key=pin, board=pins.get(pin),
                                               firmware=net, source="firmware"))
    if "assembly" in files:
        assembly = load(files["assembly"])
        sets = {}
        for key in ("bom", "placements", "dnp"):
            refs = assembly[key]
            check(isinstance(refs, list) and all(isinstance(r, str) and r.strip() for r in refs)
                  and len(set(refs)) == len(refs), f"Invalid or duplicate {key}")
            sets[key] = set(refs)
        check(sets["bom"] and sets["dnp"] <= sets["bom"], "Invalid BOM or DNP")
        expected = sets["bom"] - sets["dnp"]
        actual = sets["placements"]
        for kind, refs in (("missing", expected - actual), ("extra", actual - expected)):
            for ref in sorted(refs):
                result["findings"].append(dict(kind=kind, key=ref, source="assembly"))
    reports = load(files["checks"]) if "checks" in files else {}
    required = spec.get("required", [])
    check(isinstance(required, list) and all(isinstance(x, str) and x for x in required),
          "Expected a list of check names")
    result["checks"] = {}
    for name in sorted(set(required) | reports.keys()):
        if name not in reports:
            state = "missing"
        else:
            entry = reports[name]
            state = entry["status"]
            check(state in ("pass", "fail", "unknown"), "Unknown check state")
            if entry.get("board_sha256") != hashes["board"]:
                state = "stale"
        result["checks"][name] = state
    check(all(digest(p) == hashes[k] for k, p in files.items()), "Input changed during audit")
    result["scope"] = "Offline export consistency only. Report states are claims, not live ERC/DRC."
    return result, pins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["context", "audit", "component", "net", "record", "verify"])
    parser.add_argument("project", type=Path)
    parser.add_argument("value", nargs="?")
    args = parser.parse_args()
    result, pins = audit(args.project.resolve(strict=True))
    act, value = args.action, args.value
    if act in ("component", "net", "record", "verify") and not value:
        parser.error("Specify a reference, net or snapshot path")
    if act in ("component", "net"):
        subset = {k: v for k, v in pins.items() if
                  (k.rsplit(".", 1)[0] == value if act == "component" else v == value)}
        check(subset, "No matching pins")
        result = dict(pins=subset, board_sha256=result["sha256"]["board"])
    elif act == "context":
        for key in ("findings", "changes"):
            result[key + "_count"] = len(result.pop(key))
    elif act == "record":
        with Path(value).open("x", encoding="utf-8") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
    elif act == "verify":
        check(load(Path(value)) == result, "Evidence differs from current inputs or analysis")
        result = {"snapshot_matches": True}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        sys.exit(f"VibePCB: {exc}")
