# Project evidence · 项目证据

Use a trusted directory containing a versioned manifest and exported files. All paths are relative to that directory. The parser rejects traversal outside it. Use UTF-8 JSON. A manifest is a local handoff across sessions, with explicit goals, constraints, decisions and input identities. It does not automatically store conversations or modify your EDA project.

把版本清单和导出文件放在同一目录，路径相对该目录。清单保留目标、限制和决策，快照记录实际输入与发现。不会自动保存对话或修改 EDA 工程。

## Run the LED exercise · 运行示例

From the checkout · 在仓库根目录执行

```sh
BOARD=skills/pcb-tools/scripts/board.py
P=examples/esp32-led/project.json
python3 "$BOARD" context "$P"
python3 "$BOARD" component "$P" R1
python3 "$BOARD" net "$P" GPIO5
python3 "$BOARD" audit "$P"
python3 "$BOARD" record "$P" led-evidence.json
python3 "$BOARD" verify "$P" led-evidence.json
python3 tools/report.py "$P" -o led-review.html
```

The expected single change is R1.1 from GPIO4 to GPIO5. The declared firmware binding still says GPIO4, D1 is missing from placements, the DRC claim refers to revision A and the bench report is absent. The ERC claim matches B. All claims are synthetic. No live test ran. Try correcting the binding in a copy. Verification of the previous snapshot must fail. Pass multiple manifests to report.py to compare revisions with their input coverage. The report is an HTML evidence table, not a layout render.

示例里 R1.1 已改接 GPIO5，固件声明仍为 GPIO4，贴装缺 D1，DRC 对应旧版，缺实测报告。ERC 仅为与新版网表相符的模拟声明。可复制示例后更改引脚映射，原快照复验应失败。报告支持多份清单并排比较，展示证据表，不渲染实际 PCB。请在比较前核对各方案的输入范围。

## Format · 格式

See [project.json](../examples/esp32-led/project.json) and its sibling files.

| Key | Contract |
| --- | --- |
| schema, revision, board | Required. Integer 1, revision label, path to a JLCEDA Pro JSON netlist export. |
| previous | Optional JSON export compared by designator.pin. Added or removed pins use null on the absent side. |
| firmware | Optional JSON map of designator.pin to expected net, prepared from the active configuration. No C preprocessing or source parsing. |
| assembly | Optional object with unique reference lists bom, placements and dnp. BOM includes DNP. No checks of angles, sides or footprint. |
| checks | Optional map of check name to status (pass, fail, unknown) and board_sha256 for exact exported bytes. Mismatches are stale. |
| required | Missing entries in this list become missing. |
| goals, constraints, decisions | Optional project notes included in context and prompt. Keep sensitive information out. |

An absent optional input means unassessed. A successful audit command means analysis ran, even when there are findings. Inspect findings, checks and input coverage. Snapshot verification compares the recomputed result and hashes, without proving report authenticity. A matching netlist hash cannot establish PCB geometry, tool settings, firmware binary, real hardware performance or safety. Bind actual source and build artifacts separately before release.

未提供可选文件代表未评估。命令成功只表示分析执行成功。固件输入是人工或其他程序从当前配置整理的映射，并非自动解析源码。贴装比较仅核位号。SHA-256 对应网表文件原始字节，不能证明报告来源、布线、规则、固件或实物安全。生产放行前仍需核对真实工件和测试证据。

## Astra integration · Astra 使用方式

```sh
python3 tools/astra.py examples/esp32-led/project.json "Explain the mismatches and propose the next test."
```

The default prints a local prompt only. Review it first. Adding `--run` starts a read-only ephemeral Codex CLI call with the current account, GPT-6.3 Astra and medium reasoning. This consumes quota and sends the prompt to the model. The agent may read further files. Use only approved data in an isolated directory. The wrapper ignores user config for this invocation, does not register MCP or change the saved model. For interactive EDA use the normal Codex session and `$pcb`. The wrapper and HTML tool run from the checkout. The project query CLI and profile are included in skill installs.

默认只在本地预览提示词。加 `--run` 才会调用当前账号的 Codex 并使用额度。模型将收到摘要，也可能继续读取文件，请使用获准的隔离目录。此调用不加载用户配置，不改变默认模型。交互式 EDA 请用正常会话的 `$pcb`。Astra 启动器和 HTML 工具在仓库中运行，项目查询脚本和配置随技能安装。

The brief shows totals and up to 40 entries per collection. If truncated, inspect the full audit before concluding. Oversized briefs are rejected. Reports and snapshots may contain proprietary data. Keep them private.

Optional HTML preview · 可选俯视示意图

`preview` points to a separate [envelope file](../examples/esp32-led/envelopes.json). Supply matching revision, size_mm [width, height] and top_mm rectangles [left, top, width, height] in millimetres, origin top left. The illustrative LED dimensions are invented. No component rotation, clearance, routing or CAD verification is implied. This file is only read by report.py and is outside the netlist snapshot.

可选 preview 文件描述矩形板框与顶面元件包络，单位毫米，原点为左上角。示例尺寸为教学虚构，未从 EDA 读取。示意图不包含走线、旋转和间距验证，不计入网表快照。
