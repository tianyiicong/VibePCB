"""Schematic top-view envelopes in mm. No EDA files or external resources."""
from html import escape
from math import isfinite
from board import check, child, load


def dimension(value, positive=False):
    check(type(value) in (int, float) and abs(value) <= 1e6 and isfinite(value)
          and (not positive or value > 0), "Invalid placement dimension")
    return value


def preview(project):
    spec = load(project)
    if "preview" not in spec:
        return ""
    layout = load(child(project.parent.resolve(), spec["preview"]))
    check(layout["revision"] == spec["revision"], "Preview revision mismatch")
    width, height = [dimension(n, True) for n in layout["size_mm"]]
    result = [f'<figure><svg role="img" aria-label="Top placement" viewBox="0 0 {width} {height}">',
              f'<rect width="{width}" height="{height}" rx="1" fill="#125849"/>']
    for ref, rect in layout["top_mm"].items():
        x, y, w, h = rect
        x, y = dimension(x), dimension(y)
        w, h = dimension(w, True), dimension(h, True)
        check(0 <= x <= width-w and 0 <= y <= height-h, "Envelope outside preview bounds")
        size = min(h * .45, w / (len(ref) + 1), height / 12)
        result.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#173445" '
                      'stroke="#9de4c6" stroke-width=".12"/>')
        result.append(f'<text x="{x+w/2}" y="{y+h/2}" font-size="{size}" fill="white" '
                      f'text-anchor="middle" dominant-baseline="central">{escape(ref)}</text>')
    result.append(f'</svg><figcaption>Top · {width} × {height} mm · supplied envelope sketch only. '
                  'Not verified against CAD or included in the netlist snapshot.</figcaption></figure>')
    return "".join(result)
