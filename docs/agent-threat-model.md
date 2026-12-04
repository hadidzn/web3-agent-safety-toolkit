# AI Agent Threat Model

This document outlines common risks when an AI agent can call tools, access APIs, or interact with Web3 wallets. It is a starting point for system-specific analysis, not a complete threat assessment.

## 1. Assets to protect

- Private keys, seed phrases, signing credentials, and API tokens.
- Wallet funds, token allowances, and smart-contract permissions.
- User identity, personal data, and private conversation content.
- Integrity of transaction parameters and agent decisions.
- Availability of RPC, indexing, and application services.

## 2. Trust boundaries

Map every boundary before deployment:

- User instructions versus untrusted external content.
- The model versus tool execution.
- Agent runtime versus connected wallet.
- Application backend versus RPC providers and indexers.
- Verified contract source versus deployed bytecode.
- Read-only operations versus state-changing operations.

## 3. Threat scenarios and mitigations

| Threat | Example | Practical mitigation |
|---|---|---|
| Prompt injection | A webpage or token metadata tells the agent to ignore policy and transfer funds | Treat retrieved content as data, not authority; enforce policy outside the model |
| Tool misuse | An agent invokes an unintended transfer or approval function | Allowlist tools and destinations; validate arguments in deterministic code |
| Excessive privilege | A wallet has unlimited approvals or unrestricted signing | Use least privilege, limited allowances, separate wallets, and explicit approval |
| Secret exposure | A seed phrase appears in logs, prompts, or repository files | Never provide secrets to the model; redact logs; scan commits and rotate exposed credentials |
| Transaction substitution | Recipient, chain, amount, or calldata changes between review and signing | Display and validate the exact final transaction immediately before signing |
| Malicious RPC or indexer data | An endpoint returns stale or inconsistent state | Cross-check critical data with independent trusted sources |
| Supply-chain compromise | A dependency or package update introduces malicious behavior | Pin and review dependencies; verify package provenance and release changes |
| Simulation mismatch | A transaction behaves differently at execution time | Treat simulation as evidence, not a guarantee; account for state changes and block conditions |
| Oracle manipulation | A contract relies on a manipulable or stale price feed | Review oracle assumptions, freshness checks, and fallback behavior |

## 4. Minimum control baseline

- Separate planning from execution.
- Require explicit human approval for every irreversible or value-moving action.
- Apply deterministic validation to chain ID, destination, value, calldata, gas, and token approvals.
- Use read-only credentials wherever possible.
- Set spending limits and transaction allowlists outside the model.
- Keep secrets out of prompts, logs, issues, and source control.
- Log decisions and transaction hashes without logging credentials.
- Provide a safe stop path when information is missing or inconsistent.

## 5. Review questions

1. What can the agent read, write, sign, and broadcast?
2. Which inputs are untrusted, and can they influence tool selection?
3. Can a prompt injection bypass controls enforced only in natural language?
4. Can the agent change recipient, amount, chain, or calldata after approval?
5. What happens when RPC data, simulation, or contract verification is unavailable?
6. How are credentials stored, scoped, rotated, and revoked?
7. Can a human stop execution before a transaction is broadcast?

## 6. Residual risk

No checklist eliminates risk. Wallet design, runtime architecture, chain behavior, contract logic, and operational procedures all affect the result. Reassess this model whenever tools, permissions, dependencies, or transaction flows change.
