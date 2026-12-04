# ERC-20 Risk Report

The risk report is a deterministic explanation layer over [`tools/erc20_guard.py`](../tools/erc20_guard.py). It converts the guard's findings into fixed severity labels, plain-language explanations, and recommended next steps.

**This is not an AI model, an on-chain scanner, a smart contract audit, or a guarantee that a transaction is safe.** It uses only the input JSON supplied by the operator.

## Run

From the repository root:

```bash
python tools/risk_report.py examples/erc20-transfer-input.json
python tools/risk_report.py examples/erc20-transfer-input.json --format markdown
python tools/risk_report.py examples/erc20-transfer-input.json --format markdown --output risk-report.md
```

Use `-` as the input path to read JSON from standard input.

## Report fields

- `status`: inherited from the base guard: `BLOCK`, `REVIEW`, or `READY_FOR_HUMAN_APPROVAL`.
- `review_priority`: fixed policy label (`HIGH`, `MEDIUM`, or `LOW`), not a probability.
- `findings`: finding code, severity, explanation, and recommended action.
- `signing_permitted_by_this_tool`: always `false`.

## Severity mapping

- **HIGH:** chain, token, spender, recipient, source, or destination mismatch.
- **MEDIUM:** amount exceeds intended amount, or amount is zero.
- **LOW:** amount is below intended amount, or no configured finding exists.

A `LOW` priority / `READY_FOR_HUMAN_APPROVAL` result means only that the configured input checks found no mismatch. It does not mean the transaction is safe or approved.

## Safety boundary and limitations

- No RPC calls, chain-state lookup, contract verification, simulation, wallet connection, signing, or broadcasting.
- No balance, allowance-state, token-decimals, nonce, gas, or slippage analysis.
- Only the three canonical ERC-20 calls supported by the base guard are decoded.
- Findings and severity are deterministic local rules, not model-generated judgments.
- Always independently verify transaction details and obtain explicit human approval before signing.
