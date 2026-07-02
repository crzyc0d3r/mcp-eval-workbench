# mcp-eval-workbench

Two factors decide whether an MCP-powered LLM app works: **does the
model select the right tool**, and **does it prepare the tool call's
arguments correctly**? This repo is a dependency-free workbench that
measures both, end to end, on a deliberately tricky tool server —
and then shows that fixing nothing but the *docstrings* takes the app
from ~2/24 to 24/24 passing.

The workflow mirrors how MCP evaluation is done in practice:

1. stand up a tool server (two tools; the "sparse" variant
   intentionally ships terse, hint-free descriptions),
2. send queries through the app and log every tool call with its
   arguments and output,
3. build a test case per query (input, tools invoked, arguments,
   final response),
4. score each case with a tool-use metric: `min(tool selection score,
   argument correctness score)`, 0-1, pass threshold 0.5,
5. read the failure reasons, improve the tool descriptions, re-run.

The "LLM" here is a deterministic mock whose two failure modes are the
real ones: with no description to match against, ambiguous queries fall
back to the wrong tool; with no `Args:` spec, extracted entities are
passed in their raw surface form ("miles", "March 3, 2026") instead of
what the tool accepts (`mi`, `2026-03-03`). Swap in a real client (set
`ANTHROPIC_API_KEY=<your-key>` and implement `MockLLM.run` against your
SDK) and the metric code runs unchanged.

## Code map

| File | What it does |
| --- | --- |
| `tools.py` | The MCP-style tool server: `unit_convert` and `date_diff`, in `sparse` and `documented` variants (identical behavior, different docstrings) |
| `mock_llm.py` | Deterministic model stand-in: keyword-overlap tool selection + entity extraction, with normalization gated on the presence of an `Args:` spec |
| `cases.py` | 24 evaluation queries with expected tool + expected arguments |
| `metrics.py` | `MCPTestCase` and `ToolUseMetric` (`final = min(selection, arguments)`, threshold 0.5) |
| `run_eval.py` | Runs both variants over all cases, prints per-failure reasons and the summary |

## Evaluation flow

```mermaid
flowchart LR
    Q[24 queries] --> L[model layer<br/>mock or real client]
    T[tool server<br/>sparse or documented] --> L
    L --> C[logged tool calls<br/>+ args + outputs]
    C --> TC[MCPTestCase]
    TC --> M["ToolUseMetric<br/>min(selection, arguments)"]
    M --> R[pass/fail + failure reason]
    R -->|improve docstrings| T
```

## Run it

```bash
python run_eval.py            # failures only
python run_eval.py --verbose  # every case
```

Standard library only. Expected output: the `sparse` variant passes
~2/24 (only the queries that happen to use canonical unit codes or ISO
dates), the `documented` variant passes 24/24.

## Upstream

For production-grade MCP evaluation with the same shape — test cases
from logged tool interactions, an MCP-use metric combining tool
selection and argument correctness, multi-turn evals and dashboards —
see [DeepEval](https://github.com/confident-ai/deepeval) and the
[Model Context Protocol](https://modelcontextprotocol.io) spec. This
workbench keeps the whole loop readable in five small files.
