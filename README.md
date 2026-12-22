# VibePCB

[简体中文](README.zh-CN.md) · **v0.2.0-alpha** · Codex · JLCEDA Pro · [MITNC-1.0](LICENSE)

Ask Codex a board question in plain language. Start with `$pcb` or pick one of 12 focused skills. Try a real pin-map comparison offline before connecting an editor.

> **Try this in Codex**
>
> $pcb Compare the two revisions in examples/esp32-led. Which firmware setting might need to change? Stay read-only.

## v0.2 · GPT-6.3 Astra

[Project walkthrough](docs/projects.md) · [Benchmark and limitations](evals/README.md) · [Astra profile](profiles/gpt-6.3-astra.md)

On three paired synthetic export reviews the precompiled brief reduced median time from 26.52 s to 13.08 s versus v0.1, with all answers correct. The router alone was slower in a separate trial. See the benchmark above for scope and raw counts.

Use `$pcb` for interactive work. For repeatable export reviews, run the local analyzer first. Preview a brief with the command below. Only append `--run` when the project is approved for a model call.

```sh
python3 tools/astra.py examples/esp32-led/project.json "Explain the mismatches and propose the next test."
```

## Quick start

Use Python 3.9+ (standard library), Git and Codex. The offline example needs only Python and the files. Run from the checkout.

```sh
git clone https://github.com/tianyiicong/VibePCB.git
cd VibePCB
python3 vibepcb.py doctor
python3 skills/pcb-tools/scripts/inspect_board.py examples/esp32-led/a.json --compare examples/esp32-led/b.json
python3 vibepcb.py install
```

Look for `"R1.1": ["GPIO4", "GPIO5"]`. See the [LED exercise](examples/esp32-led/README.md) for the circuit and expected result. Start a fresh Codex session after installation. The specialist instructions and UI labels are primarily Chinese. Ask in your own language.

## Choose a workflow

| Skill | What to ask for |
| --- | --- |
| `$pcb` | Pick a workflow from a plain-language request |
| `$pcb-design` | Compare architectures, select parts, plan a schematic |
| `$pcb-layout` | Place, route and review return paths |
| `$pcb-review` | Audit a design with pin-level evidence |
| `$pcb-gpio` | Trace pins through to firmware and startup states |
| `$pcb-industrial` | Investigate power, interference and measurement errors |
| `$pcb-cost` | Compare landed costs, sourcing and substitutions |
| `$pcb-compact` | Check enclosure fit and area savings |
| `$pcb-preflight` | Assess blockers before ordering |
| `$pcb-release` | Prepare local fabrication and assembly files |
| `$pcb-debug` | Walk through low-voltage bring-up or faults |
| `$pcb-factory-test` | Build a test firmware plan or implementation |
| `$pcb-tools` | Check local capabilities or compare exported netlists |

## Editor connection and evidence

Install JLCEDA Pro separately for live operations. Set `LCEDA_CLI` to the executable if detection misses it. With your editor MCP service registered in Codex, ask `$pcb-tools` to inspect the commands and sessions read-only. The installer does not register MCP, launch the editor or change settings.

| Capability | Alpha evidence |
| --- | --- |
| Install, update, uninstall, export diff | Local tests on macOS and Python 3.10 |
| CLI discovery | Candidate path only. Check the actual executable before running it |
| MCP and CLI | Local Pro 4.1.128 environment exercised session listing via MCP and single-file format validation via both channels |
| ERC, DRC, placement, routing, export, firmware and physical tests | Agent workflows requiring available tools and project evidence. No end-to-end qualification |
| Other OS or editor versions | Unverified |

For a folder inventory, pass a directory with one `.eprj3` and optional `原理图网表.json`. For other export names pass the JSON file directly. The reader expects `components → props.Designator` and `pinInfoMap → number/net`. Compare by reference and pin number. Renumbering and stale exports can mislead. Format checks cannot establish electrical correctness. Review the actual board and test hardware before production.

## Maintenance

Default destination is `$CODEX_HOME/skills` or `~/.codex/skills`. Use a separate Codex home for existing same-name skills. For staging, append `--target PATH` to every lifecycle command. Custom targets are not registered automatically. Installation refuses collisions. Update and uninstall stop on local changes. Keep the hidden ownership manifest and back up edits before reconciling them.

```sh
git pull --ff-only
python3 vibepcb.py update
python3 -m unittest discover -s tests -v
```

To remove managed skills, run `python3 vibepcb.py uninstall`. Keep the checkout until removal. Do not run concurrent installers.

## License

Source available under [MIT + NO CLAUDE (MITNC-1.0)](LICENSE), based on [the-shop/mitnc](https://github.com/the-shop/mitnc). Section 2 restricts Anthropic and other defined parties and addresses independent users. Review the full terms before reuse or redistribution.
