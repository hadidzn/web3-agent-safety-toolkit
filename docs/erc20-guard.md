# ERC-20 Guard (offline prototype)

An offline Python command-line checker for three canonical ERC-20 calls:

- `transfer(address,uint256)`
- `approve(address,uint256)`
- `transferFrom(address,address,uint256)`

It decodes calldata and compares the result with explicit expected values supplied by the caller.

## Requirements

- Python 3.10+
- No third-party packages

## Run

From the repository root:

```bash
python tools/erc20_guard.py examples/erc20-transfer-input.json
python -m unittest discover -s tests -v
```

Save a machine-readable report:

```bash
python tools/erc20_guard.py examples/erc20-transfer-input.json --output review-report.json
```

The command prints JSON to stdout. It exits with:
- `0` when the limited offline checks are ready for separate human approval.
- `1` when the result is BLOCK or REVIEW.
- `2` when the input is invalid.

## Input fields

All examples use fictional addresses. Amounts are raw token units, not display-formatted amounts.

Common fields:
- `chain_id`, `expected_chain_id`
- `token_address`, `expected_token_address`
- `intended_amount_raw`
- `calldata`

Additional expected address fields depend on the decoded call:
- `transfer`: `expected_recipient_address`
- `approve`: `expected_spender_address`
- `transferFrom`: `expected_from_address` and `expected_to_address`

## Status meanings

- `BLOCK`: chain, token, recipient, spender, or transfer endpoints do not match expectations.
- `REVIEW`: zero or mismatched amount requires review.
- `READY_FOR_HUMAN_APPROVAL`: decoded fields match the supplied expectations. This is not authorization to sign.

## Limitations

This prototype:
- Handles only one canonical call with the exact ABI argument length.
- Does not decode multicalls, EIP-2612 `permit`, Permit2, proxies, or arbitrary contract calls.
- Does not connect to an RPC or verify token/recipient/spender identity on-chain.
- Does not check wallet identity, balances, existing allowances, token decimals, nonce, gas, or simulation.
- Does not determine whether a contract or recipient is malicious.
- Never signs or broadcasts transactions.

A passing result is not proof of transaction safety. Review the exact final transaction in a trusted wallet and require explicit human approval.
