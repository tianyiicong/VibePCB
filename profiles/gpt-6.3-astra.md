# GPT-6.3 Astra · evidence first

Use this profile when the runtime or user identifies GPT-6.3 Astra. Keep model selection under user control. For other models the same evidence rules apply.

Start from the user's decision, hard constraints and evidence needed. Pick the shortest reliable path. For a project.json with schema 1 and board, prefer a single offline query over reading long exports. From the skills root run:

    python3 pcb-tools/scripts/board.py audit PATH/project.json

Use context for a compact handoff, component PROJECT U1 or net PROJECT GND for focused questions. Read raw inputs on anomalies. For independent design options compare each manifest against the same acceptance targets. Use small read-only calculations for gaps. Do not execute untrusted project code.

Treat revisions and reference changes separately from defects. Validate claimed reports against their inputs. A digest match only binds the export. Check the actual layout, active firmware build or physical unit where required. Report observations with file/key, implications and unresolved evidence. Skip narration when a structured result is requested.

For authorized iterations keep goals, constraints and decisions in the manifest, record a new snapshot after changes and verify before resuming. Never overwrite prior evidence. A read-only review cannot create a snapshot. Stop when acceptance is supported or all remaining work needs missing evidence or authorization.
