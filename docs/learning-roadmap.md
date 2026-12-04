# Learning Roadmap

A practical sequence for learning AI agent and Web3 safety. Progress depends on hands-on practice; completing a section is not a certification.

## Stage 1 — Blockchain foundations

- Understand accounts, private/public keys, addresses, transactions, gas, nonces, and chain IDs.
- Learn the difference between native assets and tokens.
- Practice reading transactions and receipts with a block explorer.
- Understand token allowances and why approvals matter.

**Outcome:** Explain the lifecycle and key fields of a basic transaction.

## Stage 2 — Smart contract fundamentals

- Learn Solidity syntax, storage, events, modifiers, and external calls.
- Understand access control, reentrancy, arithmetic, and upgradeability.
- Read verified source code alongside deployed contract details.
- Write simple unit tests and negative tests in a local environment.

**Outcome:** Identify common contract components and formulate review questions.

## Stage 3 — AI agent architecture

- Separate model reasoning from deterministic application policy.
- Learn tool schemas, permissions, input validation, and audit logging.
- Study prompt injection and untrusted-data handling.
- Design explicit approval gates for irreversible operations.

**Outcome:** Draw trust boundaries and describe what an agent can and cannot do.

## Stage 4 — Transaction safety

- Decode calldata and verify recipients and spenders.
- Review token approvals and transaction fees.
- Use read-only mode and simulation where available.
- Require a human to approve the exact final transaction.

**Outcome:** Produce a documented transaction review without exposing secrets.

## Stage 5 — Responsible security research

- Read the scope and rules of public vulnerability disclosure programs.
- Build local test cases and use intentionally vulnerable training contracts.
- Record reproducible evidence and realistic impact.
- Respect authorization boundaries and coordinated disclosure.

**Outcome:** Submit clear, safe, in-scope reports when a valid finding is independently confirmed.

## Suggested practice rule

Use testnets, local forks, and deliberately vulnerable training environments for experiments. Never use real funds or target third-party systems without explicit authorization.
