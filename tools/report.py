"""Local HTML evidence and candidate comparison. No external resources."""
import argparse
from html import escape
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/pcb-tools/scripts"))
from board import audit
from placement import preview


def label(value):
    if isinstance(value, dict):
        return " · ".join(f"{k} = {label(v)}" for k, v in value.items()) or "—"
    if isinstance(value, list):
        return " · ".join(map(label, value)) or "—"
    return str(value) if value is not None else "—"


def table(headers, rows):
    def row(tag, cells):
        return "<tr>" + "".join(f"<{tag}>{escape(label(v))}</{tag}>" for v in cells) + "</tr>"
    return '<div class="scroll"><table>' + row("th", headers) + "".join(row("td", r) for r in rows) + "</table></div>"


def render(projects):
    page = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VibePCB · Revision review</title><style>
body{font:16px/1.55 system-ui;color:#173445;background:#eff4f7;margin:5% auto;width:90%;max-width:1050px}
article{background:white;border-top:4px solid #168179;padding:20px;margin:2em 0}
table{width:100%;border-collapse:collapse;background:white}
th,td{padding:.6em;text-align:left;border-bottom:1px solid #dae4eb;overflow-wrap:anywhere}
.scroll{overflow-x:auto;margin:1em 0}th{overflow-wrap:normal;background:#184157;color:white}code{overflow-wrap:anywhere}h2{color:#17645e}
svg{max-height:320px;width:100%}figcaption{text-align:center}figure{margin:1em 0}
@media print{article{break-before:page}}
</style><h1>VibePCB · Revision review</h1>
<p>Export consistency only. Counts depend on supplied inputs. Claims are not live tests or manufacturing approval.</p>"""]
    records = [audit(p)[0] for p in projects]
    page.append(table(["Revision", "Inputs", "Changed pins", "Findings", "Unconfirmed checks"],
                      [(r["revision"], ", ".join(r["sha256"]), len(r["changes"]) if "previous" in r["sha256"] else "—",
                        len(r["findings"]), ", ".join(k for k, v in r["checks"].items() if v != "pass")
                        if r["checks"] else "No checks") for r in records]))
    for project, r in zip(projects, records):
        page.append("<article><h2>" + escape(r["revision"]) + "</h2>")
        page.append(preview(project))
        for key in ("goals", "constraints", "decisions"):
            page.append(f"<p>{key} · {escape(label(r[key]))}</p>")
        page.append(table(["Check", "Reported state"], r["checks"].items()))
        page.append(table(["Source", "Finding", "Ref / pin", "Board", "Firmware"],
                          [(f["source"], f["kind"], f["key"], f.get("board"), f.get("firmware"))
                           for f in r["findings"]]))
        page.append(table(["Pin", "Previous net", "Current net"],
                          [(k, *pair) for k, pair in r["changes"].items()]))
        page.append(table(["Input", "SHA-256"], r["sha256"].items()))
        page.append("</article>")
    return "".join(page) + "</html>"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects", type=Path, nargs="+")
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        html = render(args.projects)
        with args.output.open("x", encoding="utf-8") as dest:
            dest.write(html)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(str(exc))
