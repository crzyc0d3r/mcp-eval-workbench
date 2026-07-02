"""Evaluate the MCP app with sparse vs documented tool descriptions.

Run:
    python run_eval.py [--verbose]
"""

from __future__ import annotations

import argparse

from cases import CASES
from metrics import MCPTestCase, ToolUseMetric
from mock_llm import MockLLM
from tools import VARIANTS


def evaluate(variant: str, verbose: bool) -> tuple[int, float]:
    tools = VARIANTS[variant]
    llm = MockLLM()
    metric = ToolUseMetric(threshold=0.5)

    passed = 0
    total_score = 0.0
    print(f"\n=== variant: {variant} "
          f"(docstrings: {'rich Args spec' if variant == 'documented' else 'terse'}) ===")
    for query, expected_tool, expected_args in CASES:
        calls, response = llm.run(query, tools)
        case = MCPTestCase(query=query, expected_tool=expected_tool,
                           expected_args=expected_args, calls=calls,
                           response=response)
        result = metric.measure(case)
        ok = metric.passed(result)
        passed += ok
        total_score += result.final
        if verbose or not ok:
            print(f"[{'PASS' if ok else 'FAIL'}] "
                  f"sel={result.selection:.2f} args={result.arguments:.2f}  "
                  f"{query}")
            if not ok:
                print(f"       {result.reason}")
    print(f"--- {variant}: {passed}/{len(CASES)} passed, "
          f"mean score {total_score / len(CASES):.2f}")
    return passed, total_score / len(CASES)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", action="store_true",
                        help="print every case, not just failures")
    args = parser.parse_args()

    sparse_passed, _ = evaluate("sparse", args.verbose)
    documented_passed, _ = evaluate("documented", args.verbose)

    print("\nSummary: identical tools, identical model, identical queries.")
    print(f"Terse docstrings:      {sparse_passed}/{len(CASES)}")
    print(f"Documented docstrings: {documented_passed}/{len(CASES)}")
    print("The difference is entirely the tool descriptions: they are the")
    print("interface the model reasons over when selecting tools and")
    print("preparing arguments.")


if __name__ == "__main__":
    main()
