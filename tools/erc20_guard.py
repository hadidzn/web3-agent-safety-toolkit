#!/usr/bin/env python3
"""Offline ERC-20 transaction policy checker.

Supported calls: transfer(address,uint256), approve(address,uint256), and
transferFrom(address,address,uint256). This tool never signs or broadcasts.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SELECTORS = {
    "a9059cbb": ("transfer", 2),
    "095ea7b3": ("approve", 2),
    "23b872dd": ("transferFrom", 3),
}
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
HEX_RE = re.compile(r"^0x[0-9a-fA-F]*$")


class InputError(ValueError):
    """Raised when the input document is malformed."""


def _required(data: dict[str, Any], key: str) -> Any:
    if key not in data or data[key] is None:
        raise InputError(f"Missing required field: {key}")
    return data[key]


def _address(value: Any, field: str) -> str:
    if not isinstance(value, str) or not ADDRESS_RE.fullmatch(value):
        raise InputError(f"{field} must be a 20-byte 0x-prefixed address")
    return value.lower()


def _decode_address(word: str, field: str) -> str:
    if len(word) != 64 or word[:24] != "0" * 24:
        raise InputError(f"Malformed ABI address word for {field}")
    return _address("0x" + word[24:], field)


def decode_erc20_call(calldata: Any) -> dict[str, Any]:
    """Decode one canonical ERC-20 transfer, approve, or transferFrom call."""
    if not isinstance(calldata, str) or not HEX_RE.fullmatch(calldata):
        raise InputError("calldata must be a 0x-prefixed hexadecimal string")
    body = calldata[2:].lower()
    if len(body) < 8:
        raise InputError("calldata is too short to contain a function selector")

    selector = body[:8]
    if selector not in SELECTORS:
        raise InputError("Unsupported selector; expected transfer, approve, or transferFrom")

    function, argument_count = SELECTORS[selector]
    expected_length = 8 + 64 * argument_count
    if len(body) != expected_length:
        raise InputError(f"Expected exactly {expected_length // 2} bytes for {function}")

    words = [body[8 + 64 * i:8 + 64 * (i + 1)] for i in range(argument_count)]
    if function in ("transfer", "approve"):
        address = _decode_address(words[0], "recipient" if function == "transfer" else "spender")
        amount = int(words[1], 16)
        key = "recipient_address" if function == "transfer" else "spender_address"
        return {"function": function, key: address, "amount_raw": amount}

    owner = _decode_address(words[0], "from")
    recipient = _decode_address(words[1], "to")
    amount = int(words[2], 16)
    return {
        "function": function,
        "from_address": owner,
        "to_address": recipient,
        "amount_raw": amount,
    }


def evaluate(document: dict[str, Any]) -> dict[str, Any]:
    """Return BLOCK, REVIEW, or READY_FOR_HUMAN_APPROVAL; never auto-approve."""
    if not isinstance(document, dict):
        raise InputError("Top-level JSON value must be an object")

    chain_id = _required(document, "chain_id")
    expected_chain_id = _required(document, "expected_chain_id")
    if not isinstance(chain_id, int) or isinstance(chain_id, bool) or chain_id <= 0:
        raise InputError("chain_id must be a positive integer")
    if not isinstance(expected_chain_id, int) or isinstance(expected_chain_id, bool) or expected_chain_id <= 0:
        raise InputError("expected_chain_id must be a positive integer")

    token = _address(_required(document, "token_address"), "token_address")
    expected_token = _address(_required(document, "expected_token_address"), "expected_token_address")
    decoded = decode_erc20_call(_required(document, "calldata"))

    findings: list[str] = []
    if chain_id != expected_chain_id:
        findings.append("CHAIN_ID_MISMATCH")
    if token != expected_token:
        findings.append("TOKEN_ADDRESS_MISMATCH")

    function = decoded["function"]
    if function == "approve":
        expected_address = _address(_required(document, "expected_spender_address"), "expected_spender_address")
        if decoded["spender_address"] != expected_address:
            findings.append("SPENDER_MISMATCH")
        amount_label = "intended_amount_raw"
    elif function == "transfer":
        expected_address = _address(_required(document, "expected_recipient_address"), "expected_recipient_address")
        if decoded["recipient_address"] != expected_address:
            findings.append("RECIPIENT_MISMATCH")
        amount_label = "intended_amount_raw"
    else:
        expected_from = _address(_required(document, "expected_from_address"), "expected_from_address")
        expected_to = _address(_required(document, "expected_to_address"), "expected_to_address")
        if decoded["from_address"] != expected_from:
            findings.append("FROM_ADDRESS_MISMATCH")
        if decoded["to_address"] != expected_to:
            findings.append("TO_ADDRESS_MISMATCH")
        amount_label = "intended_amount_raw"

    intended_amount = _required(document, amount_label)
    if not isinstance(intended_amount, int) or isinstance(intended_amount, bool) or intended_amount < 0:
        raise InputError(f"{amount_label} must be a non-negative integer")

    amount = decoded["amount_raw"]
    if amount == 0:
        findings.append("ZERO_AMOUNT")
    if amount > intended_amount:
        findings.append("AMOUNT_EXCEEDS_INTENDED")
    elif 0 < amount < intended_amount:
        findings.append("AMOUNT_BELOW_INTENDED")

    hard_mismatches = {
        "CHAIN_ID_MISMATCH", "TOKEN_ADDRESS_MISMATCH", "SPENDER_MISMATCH",
        "RECIPIENT_MISMATCH", "FROM_ADDRESS_MISMATCH", "TO_ADDRESS_MISMATCH",
    }
    if hard_mismatches.intersection(findings):
        status = "BLOCK"
    elif findings:
        status = "REVIEW"
    else:
        status = "READY_FOR_HUMAN_APPROVAL"

    return {
        "status": status,
        "signing_permitted_by_this_tool": False,
        "network": {"chain_id": chain_id, "token_address": token},
        "decoded": {key: str(value) if key == "amount_raw" else value for key, value in decoded.items()},
        "expected": {"amount_raw": str(intended_amount)},
        "findings": findings,
        "limitations": [
            "Offline checks only; no RPC or on-chain identity/state verification.",
            "No simulation, signing, broadcasting, or wallet integration.",
            "Does not decode multicalls, permit signatures, or arbitrary contract calls.",
            "A passing result is not proof that a transaction is safe.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Offline policy check for selected ERC-20 transaction calls."
    )
    parser.add_argument("input", help="Path to JSON input, or '-' for stdin")
    parser.add_argument("--output", help="Optional path to save the JSON report")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        document = json.loads(raw)
        result = evaluate(document)
    except (OSError, json.JSONDecodeError, InputError) as exc:
        result = {"status": "INVALID_INPUT", "error": str(exc)}
        rendered = json.dumps(result, indent=2)
        print(rendered)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        return 2

    rendered = json.dumps(result, indent=2)
    print(rendered)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    return 0 if result["status"] == "READY_FOR_HUMAN_APPROVAL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
