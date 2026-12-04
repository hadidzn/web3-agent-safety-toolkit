# Approval Guard (offline prototype)

A small Python command-line tool that decodes a single ERC-20 `approve(address,uint256)` call and compares it with caller-supplied transaction expectations.

## What it does

- Validates the canonical ABI shape and selector for `approve(address,uint256)`.
- Decodes the spender address and raw allowance amount.
- Compares chain ID, token address, spender address, and allowance against explicit expected values.
- Returns one of three outcomes:
  - `BLOCK` for chain, token, or spender mismatches.
  - `REVIEW` for zero, below-intended, or excessive allowance.
  - `READY_FOR_HUMAN_APPROVAL` for a matching bounded allowance.

**The tool never signs or broadcasts.** Even the ready status only means this limited offline policy check passed. It does not grant permission to execute a transaction.

## Requirements

- Python 3.10 or newer
- No third-party Python packages

## Run

From the repository root:

```bash
python tools/approval_guard.py examples/approval-guard-input.json
```

To read JSON from standard input:

```bash
cat examples/approval-guard-input.json | python tools/approval_guard.py -
```

Run unit tests:

```bash
python -m unittest discover -s tests -v
```

The example uses fictional addresses and values. It is for format demonstration only and must not be treated as a real token or spender configuration.

## Input format

See [approval-guard-input.json](../examples/approval-guard-input.json). All amounts are raw token units (the smallest indivisible unit), not human-readable decimal amounts. The caller must obtain expected values from a trusted application context; this tool does not discover or verify them.

## Limitations

- Handles only one canonical ERC-20 `approve(address,uint256)` call.
- Does not decode multicalls, permit signatures, proxy behavior, or arbitrary contract calls.
- Does not connect to a blockchain or verify token/spender identity on-chain.
- Does not check existing allowance, token decimals, wallet identity, nonce, gas, simulation, or current chain state.
- Does not determine whether a spender is malicious.
- A matching allowance is not proof that the overall transaction is safe.

Use a local environment and test data. Never paste private keys, seed phrases, or credentials into the input file.
