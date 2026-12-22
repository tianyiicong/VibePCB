# Offline export benchmark

## Measurements · 2026-12-22 · macOS · Codex CLI 0.179.0

Medians except exact counts. [Router data](router.jsonl) · [Precompiled data](brief.jsonl)

### router · gate missed

| Path | Exact | Seconds | Output tokens | Input incl. cached | Commands |
|---|---:|---:|---:|---:|---:|
| native | 3/3 | 25.2 | 428 | 58330 | 3 |
| v01 | 3/3 | 24.77 | 421 | 59591 | 3 |
| v02 | 3/3 | 26.23 | 454 | 58219 | 3 |

### brief · gate met

| Path | Exact | Seconds | Output tokens | Input incl. cached | Commands |
|---|---:|---:|---:|---:|---:|
| native | 3/3 | 26.71 | 473 | 59409 | 3 |
| v01 | 3/3 | 26.52 | 476 | 59495 | 3 |
| brief | 3/3 | 13.08 | 110 | 14254 | 0 |

The router-only path failed the efficiency gate. No explicit board.py command was observed there. With local preprocessing, two tasks needed zero recorded model shell commands. The third (seed 5) still needed three and took 24.38 s versus 24.56 s on v0.1. All paths passed all accuracy checks. The measured gain was efficiency on this task family, with no evidence of better accuracy or generally faster design.

## Reproduction

Before running, use a clean checkout with the v0.1 commit in history. Sign in to Codex. The opt-in command spends model quota for nine sequential calls. No hardware is touched. Use a clean Codex profile without personal skills. The harness also disables pcb* entries in ~/.codex/skills.

    python3 evals/bench.py --run /tmp/new-results.jsonl

Three paired fixtures with 240 parts each. Two contain defects and one has an intentional revision change with matching firmware. Answers are generated from the injected changes outside the task directory. Same model request (gpt-6.3-astra, medium), read-only sandbox, fresh ephemeral sessions, rotating order. Native sees data only. Treatment arms also get the actual installed tree and a single instruction to read its router. No reference answer is provided. No tools or reasoning logs are published.

Primary gate fixed before runs: v0.2 must return all six fields exactly on all three cases. No regression on accuracy. If accuracy ties, require a reduction in median output tokens or median wall time versus v0.1 to claim a measured benefit. Report native separately. Count invalid JSON as failure. Transport failures invalidate a run. Do not infer general PCB quality from these three paired cases. Caching, system skills and network latency can affect costs and time.

## Follow-up, separate from the initial trial

Early results showed that merely offering a tool did not guarantee its use. With the same gate, run three new paired inputs (seeds 4–6, same task family and defect patterns, fresh reference assignments). Compare native, v0.1 and a new integration that invokes tools/astra.py's brief builder BEFORE the model call. This changes the supplied evidence, not the grading key. The brief is generated solely from the project files, includes local computation time and does not load the skills tree. This measures the combined tool + model workflow, not a change in raw model reasoning. The sessions share provider caching, not conversation history.

    python3 evals/bench.py --followup --run /tmp/new-brief.jsonl
    python3 evals/summary.py /tmp/new-results.jsonl /tmp/new-brief.jsonl

## Reading the measurements

Run `python3 evals/summary.py evals/router.jsonl evals/brief.jsonl` to recompute results without a model. Raw rows contain timings and counts, no session identifiers or private exports. The model is requested via the CLI, not independently attested. CLI command counts are detected from completed command_execution events. board_cli flags explicit command strings containing board.py only, not imports or the preprocessor. Tool visibility does not establish that an instruction file was read. No system prompt, token cache or regional latency control is assumed.

This is one narrow export consistency task with six machine-scored fields. The follow-up was designed after seeing early router behavior. The seeds vary component assignments, not project families. All physical_verified answers should be false. No real assembly, routing, safety or hardware competence is measured. Tokens include the CLI context and may be cached. Do not interpret total tokens as billed cost.

## 中文复现说明

两批分别使用三份合成工程，每份有 240 个元件。每批比较三种路径，轮换调用顺序。CLI 请求 GPT-6.3 Astra、medium、临时只读会话。六项分别为改动引脚、固件映射冲突、漏贴、多贴、报告状态及是否有实测证据。只有全部字段与独立生成的答案严格相符才计为正确。第二批使用新的位号组合，缺陷模式沿用第一批。成绩只能说明这类离线核对任务的表现。

直接运行 summary.py 复算不消耗额度。bench.py 的两条复现命令各使用九次模型调用，需要完整 Git 历史、tar 与已登录的 Codex。建议使用无个人技能的干净环境。计时包含模型调用及第二批的本地摘要计算，不含准备测试目录和安装技能的时间。
