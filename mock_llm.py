"""A deterministic stand-in for the LLM in an MCP app.

It imitates the two behaviors that matter for MCP evaluation:

1. TOOL SELECTION - scored by keyword overlap between the query and
   each tool's name + description. Terse docstrings give the model
   nothing to match, so ambiguous queries fall back to a default
   (wrong) tool - exactly the failure you see with undocumented tools.
2. ARGUMENT PREPARATION - entities (numbers, units, dates) are
   extracted from the query. Whether they get *normalized* to what the
   tool actually accepts (unit codes, ISO dates) depends on whether
   the docstring contains an "Args:" spec. No spec, no normalization.

Swap this class for a real client (e.g. reading ``ANTHROPIC_API_KEY``
from the environment) to run the same benchmark against a live model;
the metric code does not change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from tools import Tool

UNIT_ALIASES = {
    "km": "km", "kilometer": "km", "kilometers": "km", "kilometre": "km",
    "kilometres": "km",
    "mi": "mi", "mile": "mi", "miles": "mi",
    "kg": "kg", "kilogram": "kg", "kilograms": "kg",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}

# Function words carry no signal for tool selection; only content words
# in the query and the docstrings should be allowed to match.
SELECT_STOP = {
    "a", "an", "the", "of", "or", "and", "to", "from", "for", "in", "is",
    "are", "was", "how", "what", "whats", "many", "much", "one", "two",
    "same", "args", "str", "float", "int", "between", "number", "code",
    "codes", "allowed", "first", "second", "format", "example", "would",
    "with", "it", "on", "at", "by", "me", "my", "i", "you", "please",
}

ISO_DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
TEXT_DATE = re.compile(r"\b(" + "|".join(MONTHS) + r")\s+(\d{1,2}),?\s+(\d{4})",
                       re.IGNORECASE)
NUMBER = re.compile(r"\b(\d+(?:\.\d+)?)\b")


@dataclass
class ToolCall:
    name: str
    args: dict
    output: object = None


class MockLLM:
    def run(self, query: str, tools: list[Tool]) -> tuple[list[ToolCall], str]:
        tool = self._select(query, tools)
        documented = "args:" in tool.description.lower()
        args = self._prepare_args(query, tool, documented)
        output = tool.call(args)
        call = ToolCall(name=tool.name, args=args, output=output)
        return [call], f"Result from {tool.name}: {output}"

    # --- tool selection ----------------------------------------------------
    def _select(self, query: str, tools: list[Tool]) -> Tool:
        q_tokens = set(_tokens(query)) - SELECT_STOP
        best, best_score = tools[0], 0
        for tool in tools:
            t_tokens = (set(tool.name.split("_"))
                        | set(_tokens(tool.description))) - SELECT_STOP
            score = len(q_tokens & t_tokens)
            if score > best_score:
                best, best_score = tool, score
        # score 0 for everything -> the model guesses the first tool.
        return best

    # --- argument preparation ------------------------------------------------
    def _prepare_args(self, query: str, tool: Tool, documented: bool) -> dict:
        raw_dates = [m.group(0) for m in ISO_DATE.finditer(query)]
        text_dates = list(TEXT_DATE.finditer(query))
        unit_words = [w for w in _tokens(query) if w in UNIT_ALIASES]
        # Strip date-looking numbers before grabbing the value operand.
        stripped = TEXT_DATE.sub(" ", ISO_DATE.sub(" ", query))
        numbers = [m.group(1) for m in NUMBER.finditer(stripped)]

        if tool.name == "date_diff":
            dates = list(raw_dates)
            for m in text_dates:
                if documented:   # the Args spec says ISO, so normalize
                    dates.append(f"{int(m.group(3)):04d}-"
                                 f"{MONTHS[m.group(1).lower()]:02d}-"
                                 f"{int(m.group(2)):02d}")
                else:            # no spec: pass the raw surface form
                    dates.append(m.group(0))
            dates = dates[:2] + [""] * (2 - len(dates[:2]))
            return {"start": dates[0], "end": dates[1]}

        # unit_convert
        units = list(unit_words)
        if documented:           # spec lists allowed codes, so normalize
            units = [UNIT_ALIASES[u] for u in units]
        units = units[:2] + [""] * (2 - len(units[:2]))
        value = float(numbers[0]) if numbers else 0.0
        return {"value": value, "unit_from": units[0], "unit_to": units[1]}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())
