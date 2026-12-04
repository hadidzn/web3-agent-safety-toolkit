#!/usr/bin/env python3
"""Offline ERC-20 approve() transaction policy checker.

This tool decodes one approve(address,uint256) call and compares it with
caller-supplied expectations. It does not connect to an RPC, verify contract
identity, simulate execution, sign, or broadcast transactions.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

APPROVE_SELECTOR = "095ea7b3"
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


def decode_approve(calldata: Any) -> tuple[str, int]:
    """Decode canonical ABI calldata for approve(address,uint256)."""
    if not isinstance(calldata, str) or not HEX_RE.fullmatch(calldata):
        raise InputError("calldata must be a 0x-prefixed hexadecimal string")
    body = calldata[2:]
    if len(body) != 8 + 64 + 64:
        raise InputError("Expected exactly 68 bytes of approve(address,uint256) calldata")
    if body[:8].lower() != APPROVE_SELECTOR:
        raise InputError("Unsupported function selector; expected approve(address,uint256)")

    address_word = body[8:72]
    # ABI-encoded addresses are left-padded to 32 bytes.
    if address_word[:24] != "0" * 24:
        raise InputError("Malformed ABI address word: non-zero high-order padding")
    spender = "0x" + address_word[24:]
    amount = int(body[72:136], 16)
    return _address(spender, "decoded spender"), amount


def evaluate(document: dict[str, Any]) -> dict[str, Any]:
    """Return BLOCK, REVIEW, or READY_FOR_HUMAN_APPROVAL (never auto-approve)."""
    if not isinstance(document, dict):
        raise InputError("Top-level JSON value must be an object")

    chain_id = _required(document, "chain_id")
    expected_chain_id = _required(document, "expected_chain_id")
    if not isinstance(chain_id, int) or isinstance(chain_id, bool):
        raise InputError("chain_id must be an integer")
    if not isinstance(expected_chain_id, int) or isinstance(expected_chain_id, bool):
        raise InputError("expected_chain_id must be an integer")

    token = _address(_required(document, "token_address"), "token_address")
    expected_token = _address(_required(document, "expected_token_address"), "expected_token_address")
    spender, allowance = decode_approve(_required(document, "calldata"))
    expected_spender = _address(_required(document, "expected_spender_address"), "expected_spender_address")

    intended_amount = _required(document, "intended_amount_raw")
    if not isinstance(intended_amount, int) or isinstance(intended_amount, bool) or intended_amount < 0:
        raise InputError("intended_amount_raw must be a non-negative integer")

    findings: list[str] = []
    if chain_id != expected_chain_id:
        findings.append("CHAIN_ID_MISMATCH")
    if token != expected_token:
        findings.append("TOKEN_ADDRESS_MISMATCH")
    if spender != expected_spender:
        findings.append("SPENDER_MISMATCH")
    if allowance == 0:
        findings.append("ZERO_ALLOWANCE")
    if allowance > intended_amount:
        findings.append("ALLOWANCE_EXCEEDS_INTENDED_AMOUNT")
    elif 0 < allowance < intended_amount:
        findings.append("ALLOWANCE_BELOW_INTENDED_AMOUNT")

    # Any mismatch blocks. A bounded, matching allowance is only ready for
    # a separate human approval step; it is never permission to sign here.
    hard_mismatches = {"CHAIN_ID_MISMATCH", "TOKEN_ADDRESS_MISMATCH", "SPENDER_MISMATCH"}
    if hard_mismatches.intersection(findings):
        status = "BLOCK"
    elif findings:
        status = "REVIEW"
    else:
        status = "READY_FOR_HUMAN_APPROVAL"

    return {
        "status": status,
        "signing_permitted_by_this_tool": False,
        "decoded": {
            "function": "approve(address,uint256)",
            "spender_address": spender,
            "allowance_raw": str(allowance),
            "intended_amount_raw": str(intended_amount),
        },
        "findings": findings,
        "note": (
            "This offline check does not verify on-chain identity or state, "
            "simulate execution, or authorize signing. A human must inspect "
            "the exact final transaction in a trusted wallet."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Offline policy check for a single ERC-20 approve() transaction."
    )
    parser.add_argument("input", help="Path to a JSON input file, or '-' for stdin")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        document = json.loads(raw)
        result = evaluate(document)
    except (OSError, json.JSONDecodeError, InputError) as exc:
        print(json.dumps({"status": "INVALID_INPUT", "error": str(exc)}, indent=2))
        return 2

    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "READY_FOR_HUMAN_APPROVAL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
