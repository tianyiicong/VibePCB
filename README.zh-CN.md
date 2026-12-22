# VibePCB

[English](README.md) · **v0.2.0-alpha** · Codex · 嘉立创 EDA 专业版 · [MITNC-1.0](LICENSE)

在 Codex 里输入 `$pcb`，说出你正在做什么、遇到了什么问题。它会从 12 个专项技能里选择相应流程。第一次使用可以先做一个不用打板、也不用打开 EDA 的小实验。

## v0.2 · GPT-6.3 Astra

[项目清单与操作示例](docs/projects.md) · [对照实验与局限](evals/README.md) · [Astra 工作配置](profiles/gpt-6.3-astra.md)

三份配对合成网表审查中，预计算路径与 v0.1 均全对，耗时中位数从 26.52 秒降至 13.08 秒。另一批试验中仅调整技能入口反而更慢。适用范围和原始计数见上方对照实验。

日常交互继续用 `$pcb`。重复审查网表时，可先在本地算出引脚、固件和贴装差异，再让模型解释。以下命令仅预览摘要，确认工程允许提交给模型后再加 `--run`。

```sh
python3 tools/astra.py examples/esp32-led/project.json "解释这些变化的影响，推荐下一项验证。"
```

## 五分钟体验

准备 Git、Python 3.9 及以上版本和 Codex。脚本只用 Python 标准库。以下命令在仓库根目录执行。

```sh
git clone https://github.com/tianyiicong/VibePCB.git
cd VibePCB
python3 vibepcb.py doctor
python3 skills/pcb-tools/scripts/inspect_board.py examples/esp32-led/a.json --compare examples/esp32-led/b.json
python3 vibepcb.py install
```

看到 `"R1.1": ["GPIO4", "GPIO5"]` 表示电阻 R1 的第 1 脚从 GPIO4 改接到了 GPIO5。[查看示例电路与练习](examples/esp32-led/README.md)。

安装完成后，在本仓库新开 Codex 会话，试着输入下面这句话。

> $pcb 比较 examples/esp32-led 里的两个版本。为什么换了新版后，原来的程序可能点不亮灯？只读分析。

## 需要哪个技能？

| 入口 | 适用场景 |
| --- | --- |
| `$pcb` | 用大白话描述需求，自动选择下一步 |
| `$pcb-design` | 产品构思、方案选型、原理图 |
| `$pcb-layout` | 布局、布线、铺铜、回流检查 |
| `$pcb-review` | 只读找错，列出位号、引脚和证据 |
| `$pcb-gpio` | 核对启动、下载和固件引脚 |
| `$pcb-industrial` | 排查供电、干扰、称重与长期运行风险 |
| `$pcb-cost` | 查料、核报价、分析替代和降本 |
| `$pcb-compact` | 缩板、装配空间和外壳干涉 |
| `$pcb-preflight` | 打样前检查，列出阻断项与未验证项 |
| `$pcb-release` | 在本地整理制板与贴装资料 |
| `$pcb-debug` | 低压板首次上电与故障定位 |
| `$pcb-factory-test` | 建立独立测试固件和出厂报告 |
| `$pcb-tools` | 工具链检查、工程盘点、网表比较 |

## 接入嘉立创专业版

使用实时编辑器能力前，请单独安装桌面专业版。找不到 CLI 时可以把环境变量 `LCEDA_CLI` 指向可执行文件。已有 MCP 服务接入 Codex 时，可输入 `$pcb-tools 只读检查嘉立创 MCP、CLI 和当前工程身份`。安装器不会注册 MCP、启动编辑器或修改全局配置。

| 功能 | 当前验证范围 |
| --- | --- |
| 安装、更新、卸载和网表比较 | macOS、Python 3.10 本地测试 |
| 自动探测 | 只定位候选程序，未启动或证明可用 |
| MCP 与 CLI | 本机专业版 4.1.128 环境测过 MCP 会话列表、MCP 与 CLI 单文件格式校验 |
| ERC、DRC、自动绘板、导出、固件与实测 | 提供工作流程，依赖实际工程和工具，尚未端到端验证 |
| 其他系统或版本 | 待验证 |

工程目录模式要求一个 `.eprj3`，可带 `原理图网表.json`。其他文件名可直接传 JSON 路径。输入结构见示例，比较依据是位号和脚号。位号重排、过期网表都会影响结果。文件格式通过不能证明电路正确，生产前须复核设计并验证样机。

## 更新、测试与卸载

默认安装到 `$CODEX_HOME/skills`，未设置时为 `~/.codex/skills`。同名技能会阻止安装，可改用独立的 CODEX_HOME。仅试装时可在安装、更新和卸载命令后加同一个 `--target 目录`，自定义目录不会自动注册。保留安装目录下的隐藏清单，避免并发安装。本地修改会阻止更新与卸载，请先备份并核对差异。

```sh
git pull --ff-only
python3 vibepcb.py update
python3 -m unittest discover -s tests -v
```

卸载时在删除仓库前运行 `python3 vibepcb.py uninstall`，仅移除本工具管理的技能。

## 许可

采用 [MIT + NO CLAUDE（MITNC-1.0）](LICENSE)，模板来自 [the-shop/mitnc](https://github.com/the-shop/mitnc)。源码可见，第 2 节涉及 Anthropic 等特定主体的限制及独立用户条款。复用、分发前请阅读完整许可。
