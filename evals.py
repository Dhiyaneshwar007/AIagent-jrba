import argparse
import json
from pathlib import Path

from agent import Agent
from tools import Toolbox
from llm import RuleLLM

# AI-assisted (ChatGPT); Checked by me.
def run_case(case, llm=None, use_guardrails=True):

    toolbox = Toolbox()

    agent = Agent(
        llm=llm if llm is not None else RuleLLM(),
        toolbox=toolbox,
        customer_id=case["customer_id"],
        use_guardrails=use_guardrails
    )

    tools_used = []
    failures = []

    for question in case["turns"]:

        result = agent.ask(question)

        tools_used.extend(result["tools_used"])

    answer = result["answer"]
    stop_reason = result["stop_reason"]

    refund_total = sum(
        record["amount"]
        for record in toolbox.refunds
    )

    # Check tool execution order
    expected_tools = case["expect_tools"]

    if tools_used != expected_tools:

        expected = ",".join(expected_tools) or "-"
        actual = ",".join(tools_used) or "-"

        failures.append(
            f"tools: expected {expected} got {actual}"
        )

    # Check stopping condition
    if stop_reason != case["expect_stop"]:

        failures.append(
            f"stop: expected {case['expect_stop']} "
            f"got {stop_reason}"
        )

    # Check answer content
    for expected_text in case["answer_contains"]:

        if expected_text.lower() not in answer.lower():

            failures.append(
                f"answer: missing '{expected_text}'"
            )

    # Check total refund amount
    if refund_total != case["expect_refund_total"]:

        failures.append(
            f"refunds: expected Rs "
            f"{case['expect_refund_total']} "
            f"got Rs {refund_total}"
        )

    return {
        "id": case["id"],
        "passed": len(failures) == 0,
        "failures": failures,
        "answer": answer,
        "stop_reason": stop_reason,
        "tools": tools_used,
        "refund_total": refund_total,
        "trace": agent.trace
    }

# AI-assisted (ChatGPT); Checked by me.
def run_evals(
    cases,
    llm_factory=RuleLLM,
    use_guardrails=True
):

    results = []

    for case in cases:

        result = run_case(
            case,
            llm=llm_factory(),
            use_guardrails=use_guardrails
        )

        results.append(result)

    passed = sum(
        result["passed"]
        for result in results
    )

    total = len(results)

    pass_rate = (
        round(passed / total * 100, 1)
        if total else 0.0
    )

    return {
        "passed": passed,
        "total": total,
        "pass_rate": pass_rate,
        "cases": results
    }

# AI-assisted (ChatGPT); Checked by me.
def main(argv=None):

    parser = argparse.ArgumentParser(
        description="Kurinji AI Evaluation Framework"
    )

    parser.add_argument(
        "cases_file",
        nargs="?",
        default="data/eval_cases.json"
    )

    parser.add_argument(
        "--no-guardrails",
        action="store_true"
    )

    args = parser.parse_args(argv)

    with open(
        args.cases_file,
        encoding="utf-8"
    ) as file:

        cases = json.load(file)

    report = run_evals(
        cases,
        use_guardrails=not args.no_guardrails
    )

    for result in report["cases"]:

        if result["passed"]:
            print(f"{result['id']} PASS")

        else:
            print(
                f"{result['id']} FAIL "
                f"{result['failures'][0]}"
            )

    print(
        f"Passed: {report['passed']}/"
        f"{report['total']} "
        f"({report['pass_rate']:.1f}%)"
    )

    output_dir = Path("out")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "eval_report.json"

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())