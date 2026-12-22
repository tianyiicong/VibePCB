---
name: pcb-tools
description: 探测嘉立创 EDA 专业版 MCP、桌面 CLI、工程网表和 PCB 自动化能力。
---

# 开发环境与自动化

先运行本技能的 python3 scripts/doctor.py，区分找到可执行文件和实际运行成功。再调查工程格式、版本管理、已有验证器与 ESP-IDF。读脚本再决定能否运行，旧版可能硬编码路径或写回。按任务列出读取、网表、格式、ERC/DRC、预览、BOM、Gerber、3D、版本比较和构建的实际命令、输入、结果和限制。区分帮助中存在、调用成功、需会话、需人工。只调查时不改环境。

本技能目录内运行 python3 scripts/inspect_board.py "目标版本目录" 可离线列源文件、网表统计。加 --pins 输出位号脚号网络，或 --compare "另一版本目录" 比较导出网表。可直接传入网表 JSON 文件，也支持含单个 .eprj3 和原理图网表.json 的目录，导出时间与实际源版本须另核。

用户要求实现自动化时复用现有工具，按需建立检查、差异、预览、打包及测试入口。命令应返回可靠退出码，区分检查失败与工具不可用，用真实样本和损坏输入验证，禁止空目标假通过。

以用户语言说明证据和未验证项。审计只读，修改前保留副本，改后读回。不要擅自上传、烧录或下单。
Astra 或 project.json 任务按需读取同级 pcb-tools/gpt-6.3-astra.md（源码目录见 ../../profiles/gpt-6.3-astra.md）。离线项目使用 python3 scripts/board.py audit PROJECT，按需改用 context、component 或 net。

## 嘉立创专业版操作

- 按指定版本定位 .eprj3 及同目录 sch、pcb、原理图网表.json、校验和工程导出。多版并存不按最新猜。只需资料时离线读取。需要时用同级技能目录 pcb-tools/scripts/inspect_board.py 读取导出网表，不能代替实时同步检查。
- 用 MCP 时先 LCEDA_Pro_help({})，再 discover 查路径、help({path}) 查参数、LCEDA_Pro_call({path,input}) 执行。session.list 查 alive，会话路径为空时核实工程和文档 ID，禁止仅凭标题写入。目录工程双向同步，避免编辑器和磁盘并写。审计需重铺或保存时只在隔离副本执行。不关闭用户窗口、不切全局模式。
- 在同级 pcb-tools 目录运行 python3 scripts/doctor.py，确认 CLI 位置后以实际路径替换示例中的程序名。CLI 示例 `LCEDA-Pro format validate --file "源文件绝对路径"`，对 .esch2/.epcb2 逐文件使用。MCP 对应 format.validate 输入 file。检查外层 ok 和 CLI value.ok 或 MCP data.ok，保留警告及跨文件未核引用。参数以当前帮助为准。失败可换另一通道，不能降级规则。
- 格式校验只查文件结构。需电气和布线检查时用 doc.api 核对 sch_Drc、pcb_Drc 方法及参数和当前脚本执行接口，确认文档、全页范围、严格规则与飞线总量。分列执行结果、历史记录与实物未测项。
