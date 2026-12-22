"""Recompute paired medians and guard against missing or duplicate trials."""
import json
from pathlib import Path
import statistics
import sys


def summarize(rows, arms, seeds):
    pairs = {(r["arm"], r["seed"]) for r in rows}
    if len(pairs) != len(rows) or pairs != {(a, s) for a in arms for s in seeds}:
        raise ValueError("Unexpected, missing or duplicate trial")
    summary = {}
    for arm in arms:
        group = [r for r in rows if r["arm"] == arm]
        summary[arm] = dict(exact=sum(r["exact"] is True for r in group),
                            seconds=statistics.median(r["seconds"] for r in group),
                            commands=statistics.median(r["commands"] for r in group))
        for metric in ("output_tokens", "input_tokens", "cached_input_tokens"):
            summary[arm][metric] = statistics.median(r["usage"][metric] for r in group)
    ref, test = summary["v01"], summary[arms[-1]]
    passed = test["exact"] == len(seeds) and any(test[key] < ref[key] for key in ("seconds", "output_tokens"))
    return summary, passed


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        rows = [json.loads(line) for line in Path(arg).read_text().splitlines()]
        followup = any(row["arm"] == "brief" for row in rows)
        summary, passed = summarize(rows, ["native", "v01", "brief" if followup else "v02"],
                                    (4, 5, 6) if followup else (1, 2, 3))
        print(arg, json.dumps(summary, indent=2), "gate:", passed)
