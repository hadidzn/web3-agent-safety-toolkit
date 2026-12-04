#!/usr/bin/env python3
"""Deterministic risk report for the offline ERC-20 policy checker.

This is a rule-based reporting layer, not an AI model or an on-chain auditor.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from tools.erc20_guard import InputError, evaluate


FINDING_DETAILS = {
    "CHAIN_ID_MISMATCH": ("HIGH", "The supplied chain ID differs from the expected chain.", "Stop. Verify the network in the wallet and transaction context."),
    "TOKEN_ADDRESS_MISMATCH": ("HIGH", "The token contract address differs from the expected token.", "Stop. Independently verify the token contract address."),
    "SPENDER_MISMATCH": ("HIGH", "The approval spender differs from the expected spender.", "Stop. Verify the spender contract and why it needs an allowance."),
    "RECIPIENT_MISMATCH": ("HIGH", "The transfer recipient differs from the intended recipient.", "Stop. Confirm the destination address through a trusted channel."),
    "FROM_ADDRESS_MISMATCH": ("HIGH", "The transferFrom source differs from the expected source.", "Stop. Verify the token owner/source address."),
    "TO_ADDRESS_MISMATCH": ("HIGH", "The transferFrom destination differs from the expected destination.", "Stop. Verify the destination address."),
    "AMOUNT_EXCEEDS_INTENDED": ("MEDIUM", "The decoded amount exceeds the amount stated as intended.", "Do not proceed until the amount is corrected or the intent is explicitly re-confirmed."),
    "AMOUNT_BELOW_INTENDED": ("LOW", "The decoded amount is below the amount stated as intended.", "Check whether a partial amount is intentional."),
    "ZERO_AMOUNT": ("MEDIUM", "The transaction encodes a zero token amount.", "Confirm that a zero-value call is intentional and useful."),
}


def build_report(document: dict[str, Any]) -> dict[str, Any]:
    """Build a human-readable deterministic report from the base guard result."""
    guard = evaluate(document)
    findings = []
    for code in guard["findings"]:
        severity, explanation, action = FINDING_DETAILS[code]
        findings.append({
            "code": code,
            "severity": severity,
            "explanation": explanation,
            "recommended_action": action,
        })

    if guard["status"] == "BLOCK":
        priority = "HIGH"
        summary = "A critical transaction-context mismatch was detected. Do not proceed."
    elif guard["status"] == "REVIEW":
        priority = "MEDIUM"
        summary = "The transaction needs human review before any signing decision."
    else:
        priority = "LOW"
        summary = "No configured policy mismatch was detected. This is not proof of safety."

    return {
        "report_type": "DETERMINISTIC_ERC20_POLICY_REPORT",
        "status": guard["status"],
        "review_priority": priority,
        "summary": summary,
        "signing_permitted_by_this_tool": False,
        "transaction": {
            "function": guard["decoded"]["function"],
            "chain_id": guard["network"]["chain_id"],
            "token_address": guard["network"]["token_address"],
            "decoded": guard["decoded"],
            "expected": guard["expected"],
        },
        "findings": findings,
        "base_guard_findings": guard["findings"],
        "limitations": guard["limitations"] + [
            "Finding severity is a fixed local policy mapping, not a probability or financial-loss estimate.",
            "This report is deterministic; it does not use an AI model or external data.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# ERC-20 Transaction Risk Report",
        "",
        f"- **Status:** {report['status']}",
        f"- **Review priority:** {report['review_priority']}",
        f"- **Signing permitted by this tool:** {str(report['signing_permitted_by_this_tool']).lower()}",
        "",
        report["summary"],
        "",
        "## Transaction",
        "",
        f"- Function: `{report['transaction']['function']}`",
        f"- Chain ID: `{report['transaction']['chain_id']}`",
        f"- Token: `{report['transaction']['token_address']}`",
        f"- Decoded arguments: `{json.dumps(report['transaction']['decoded'], sort_keys=True)}`",
        "",
        "## Findings",
        "",
    ]
    if report["findings"]:
        for finding in report["findings"]:
            lines.extend([
                f"### {finding['severity']}: {finding['code']}",
                "",
                finding["explanation"],
                "",
                f"**Recommended action:** {finding['recommended_action']}",
                "",
            ])
    else:
        lines.extend(["No configured policy findings.", ""])
    lines.extend(["## Limitations", ""])
    lines.extend(f"- {item}" for item in report["limitations"])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a deterministic risk report for a supported ERC-20 call."
    )
    parser.add_argument("input", help="Path to JSON input, or '-' for stdin")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", help="Optional path to save the report")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        document = json.loads(raw)
        report = build_report(document)
        rendered = json.dumps(report, indent=2) if args.format == "json" else render_markdown(report)
    except (OSError, json.JSONDecodeError, InputError) as exc:
        rendered = json.dumps({"status": "INVALID_INPUT", "error": str(exc)}, indent=2)
        print(rendered)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        return 2

    print(rendered)
    if args.output:
        Path(args.output).write_text(rendered + ("" if rendered.endswith("\n") else "\n"), encoding="utf-8")
    return 0 if report["status"] == "READY_FOR_HUMAN_APPROVAL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
