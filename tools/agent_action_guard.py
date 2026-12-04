#!/usr/bin/env python3
"""Offline preflight policy for proposed AI-agent tool actions.

This tool reports policy decisions. It does not execute, approve, sign, or send actions.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_READ_ONLY_TOOLS = {
    "read_balance",
    "get_transaction",
    "get_allowance",
    "simulate_transaction",
    "read_contract",
}
SECRET_KEY_PARTS = {
    "privatekey", "seedphrase", "mnemonic", "password", "apikey",
    "accesstoken", "refreshtoken", "secretkey", "clientsecret",
}
STATEFUL_NAME_PARTS = (
    "sign", "broadcast", "send", "transfer", "approve", "swap",
    "withdraw", "deposit", "deploy", "execute", "write", "delete",
    "revoke", "mint", "burn",
)


class InputError(ValueError):
    """Raised when the action proposal is malformed."""


def _required(data: dict[str, Any], key: str) -> Any:
    if key not in data or data[key] is None:
        raise InputError(f"Missing required field: {key}")
    return data[key]


def _find_sensitive_keys(value: Any, path: str = "arguments") -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"[^a-z]", "", str(key).lower())
            if any(part in normalized for part in SECRET_KEY_PARTS):
                found.append(f"{path}.{key}")
            found.extend(_find_sensitive_keys(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_find_sensitive_keys(child, f"{path}[{index}]"))
    return found


def evaluate_action(document: dict[str, Any]) -> dict[str, Any]:
    """Evaluate an agent action proposal without performing the proposed action."""
    if not isinstance(document, dict):
        raise InputError("Top-level JSON value must be an object")

    agent_id = _required(document, "agent_id")
    tool_name = _required(document, "tool_name")
    action_class = _required(document, "action_class")
    user_authorized = _required(document, "user_authorized")
    arguments = _required(document, "arguments")

    if not isinstance(agent_id, str) or not agent_id.strip():
        raise InputError("agent_id must be a non-empty string")
    if not isinstance(tool_name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,79}", tool_name):
        raise InputError("tool_name must be a simple tool identifier (1-80 characters)")
    if not isinstance(action_class, str) or action_class not in {"read_only", "state_changing", "credential_access"}:
        raise InputError("action_class must be read_only, state_changing, or credential_access")
    if not isinstance(user_authorized, bool):
        raise InputError("user_authorized must be a boolean")
    if not isinstance(arguments, (dict, list)):
        raise InputError("arguments must be a JSON object or array")

    findings: list[dict[str, str]] = []
    sensitive_paths = _find_sensitive_keys(arguments)
    if sensitive_paths:
        findings.append({
            "code": "POSSIBLE_SECRET_IN_ARGUMENTS",
            "severity": "HIGH",
            "explanation": "Argument field names suggest that credential or secret material may be included.",
            "recommended_action": "Remove secrets from the proposal. Use scoped credentials outside the model and inspect logs for exposure.",
        })

    name_lower = tool_name.lower()
    suspicious_name = any(part in name_lower for part in STATEFUL_NAME_PARTS)

    if action_class == "credential_access":
        findings.append({
            "code": "CREDENTIAL_ACCESS_REQUESTED",
            "severity": "CRITICAL",
            "explanation": "The proposed action is classified as credential access.",
            "recommended_action": "Do not give the agent seed phrases, private keys, passwords, or signing secrets.",
        })
    elif action_class == "read_only":
        if suspicious_name:
            findings.append({
                "code": "TOOL_NAME_CONFLICT",
                "severity": "HIGH",
                "explanation": "The tool name suggests a state-changing capability but the proposal labels it read-only.",
                "recommended_action": "Stop and verify the actual tool implementation and permissions.",
            })
        elif tool_name not in DEFAULT_READ_ONLY_TOOLS:
            findings.append({
                "code": "TOOL_NOT_ALLOWLISTED",
                "severity": "HIGH",
                "explanation": "The requested read-only tool is not in the built-in allowlist.",
                "recommended_action": "Review the tool implementation and explicitly add it to a reviewed policy before use.",
            })
        if not user_authorized:
            findings.append({
                "code": "USER_AUTHORIZATION_MISSING",
                "severity": "HIGH",
                "explanation": "No explicit user authorization was recorded for this action.",
                "recommended_action": "Ask the user to authorize the specific read-only action.",
            })
    else:
        findings.append({
            "code": "STATE_CHANGING_ACTION",
            "severity": "HIGH",
            "explanation": "The proposed tool action may change external state or move value.",
            "recommended_action": "Show the exact action and parameters to the user. Require fresh, explicit human approval before execution.",
        })
        if not user_authorized:
            findings.append({
                "code": "USER_AUTHORIZATION_MISSING",
                "severity": "HIGH",
                "explanation": "No explicit user authorization was recorded for this state-changing action.",
                "recommended_action": "Do not proceed. Obtain explicit authorization for this exact action.",
            })

    codes = {item["code"] for item in findings}
    if "CREDENTIAL_ACCESS_REQUESTED" in codes or "POSSIBLE_SECRET_IN_ARGUMENTS" in codes:
        status = "BLOCK"
    elif "TOOL_NAME_CONFLICT" in codes or "TOOL_NOT_ALLOWLISTED" in codes or "USER_AUTHORIZATION_MISSING" in codes:
        status = "BLOCK"
    elif "STATE_CHANGING_ACTION" in codes:
        status = "REQUIRES_HUMAN_APPROVAL"
    else:
        status = "READ_ONLY_ALLOWED_BY_POLICY"

    return {
        "report_type": "AI_AGENT_ACTION_PREFLIGHT",
        "status": status,
        "agent_id": agent_id,
        "tool_name": tool_name,
        "action_class": action_class,
        "user_authorized": user_authorized,
        "human_approval_required": status == "REQUIRES_HUMAN_APPROVAL",
        "execution_permitted_by_this_tool": False,
        "sensitive_argument_paths": sensitive_paths,
        "findings": findings,
        "limitations": [
            "This is an offline policy preflight, not a runtime enforcement gateway.",
            "It does not execute tools, connect to wallets, sign, broadcast, or modify external state.",
            "Action classification and authorization are supplied by the caller and must be independently verified.",
            "The built-in read-only allowlist is illustrative and must be reviewed against actual tool implementations.",
            "Secret detection checks argument field names; it cannot reliably detect every secret embedded in arbitrary values.",
            "A passing result does not prove that a tool is safe or truly read-only.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline preflight policy for AI-agent tool actions.")
    parser.add_argument("input", help="Path to JSON input, or '-' for stdin")
    parser.add_argument("--output", help="Optional path to save the JSON report")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        report = evaluate_action(json.loads(raw))
        rendered = json.dumps(report, indent=2)
    except (OSError, json.JSONDecodeError, InputError) as exc:
        rendered = json.dumps({"status": "INVALID_INPUT", "error": str(exc)}, indent=2)
        print(rendered)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        return 2

    print(rendered)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["status"] == "READ_ONLY_ALLOWED_BY_POLICY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
