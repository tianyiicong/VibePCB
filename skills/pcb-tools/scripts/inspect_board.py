"""Read-only LCEDA folder and exported netlist inventory."""
import argparse
import json
import sys
from pathlib import Path

def read(folder):
    root = Path(folder).resolve(strict=True)
    if root.is_file():
        export = root
        report = dict(export=str(export), sources=[], netlist=None)
    else:
        projects = list(root.glob('*.eprj3'))
        if len(projects) != 1:
            raise ValueError(f'{root}: expected one .eprj3, found {len(projects)}')
        files = sorted(str(f.relative_to(root)) for d,ext in [('sch','*.esch2'),('pcb','*.epcb2')]
                       for f in (root/d).rglob(ext))
        report = dict(project=str(projects[0]), sources=files, netlist=None)
        export = root/'原理图网表.json'
    pins = {}
    if export.is_file():
        data = json.loads(export.read_text(encoding='utf-8-sig'))
        parts = data['components']
        refs = set()
        for item in parts.values():
            ref = item['props']['Designator'].strip()
            if not ref or ref in refs:
                raise ValueError(f'Empty or duplicate designator {ref!r}')
            refs.add(ref)
            for pin in item['pinInfoMap'].values():
                raw = pin['number']
                if type(raw) not in (str, int):
                    raise ValueError('Invalid pin number')
                number = str(raw).strip()
                key = f'{ref}.{number}'
                if not number or key in pins or not isinstance(pin['net'],str):
                    raise ValueError(f'Invalid or duplicate pin {key}')
                pins[key] = pin['net']
        if not pins:
            raise ValueError('Empty pin map')
        report['netlist'] = dict(version=data.get('version'), components=len(parts),
                                 pins=len(pins), named_nets=len(set(pins.values())-{''}))
    return report,pins

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('--pins',action='store_true')
    parser.add_argument('--compare')
    args = parser.parse_args()
    result,pins = read(args.folder)
    if (args.pins or args.compare) and not pins:
        raise ValueError('Missing 原理图网表.json')
    if args.pins:
        result['pins'] = pins
    if args.compare:
        result['other'],other = read(args.compare)
        if not other:
            raise ValueError('Missing comparison netlist')
        result['changes'] = {k:[pins.get(k),other.get(k)] for k in sorted(pins.keys()|other.keys())
                             if pins.get(k)!=other.get(k)}
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,AttributeError,TypeError) as exc:
        sys.exit(f'Cannot inspect board: {exc}')
