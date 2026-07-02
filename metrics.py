"""Scoring for MCP-style tool interactions.

Two factors dominate how well an MCP app works:
1. did the model select the right tool, and
2. did it prepare the tool call's arguments correctly?

The metric scores both and takes the MINIMUM: a perfectly-argued call
to the wrong tool is worthless, and so is the right tool with mangled
arguments. Scores are 0-1 with a 0.5 pass threshold by default.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from mock_llm import ToolCall


@dataclass
class MCPTestCase:
    query: str
    expected_tool: str
    expected_args: dict
    calls: list[ToolCall] = field(default_factory=list)
    response: str = ""


@dataclass
class MetricResult:
    selection: float
    arguments: float
    reason: str

    @property
    def final(self) -> float:
        return min(self.selection, self.arguments)


class ToolUseMetric:
    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = threshold

    def measure(self, case: MCPTestCase) -> MetricResult:
        called = [c.name for c in case.calls]
        if case.expected_tool not in called:
            return MetricResult(0.0, 0.0,
                                f"wrong tool: called {called}, "
                                f"expected {case.expected_tool}")
        # Penalize noise: extra calls to other tools halve the score.
        selection = 1.0 if called == [case.expected_tool] else 0.5

        call = next(c for c in case.calls if c.name == case.expected_tool)
        expected, actual = case.expected_args, call.args
        correct = sum(1 for k, v in expected.items() if actual.get(k) == v)
        denom = max(len(expected), len(actual)) or 1
        arguments = correct / denom
        if arguments == 1.0:
            reason = "correct tool, correct arguments"
        else:
            wrong = {k: (actual.get(k), v) for k, v in expected.items()
                     if actual.get(k) != v}
            reason = f"argument mismatches (got, want): {wrong}"
        return MetricResult(selection, arguments, reason)

    def passed(self, result: MetricResult) -> bool:
        return result.final >= self.threshold
