# Web3 Agent Safety Toolkit

An open-source, documentation-first toolkit for **AI agent security**, **Web3 transaction safety**, and **smart contract risk assessment**.

The goal is to make practical safety checks understandable and repeatable for developers, researchers, and people experimenting with AI agents that interact with blockchain systems.

> **Project status:** Early-stage documentation project. The checklists are educational aids, not automated security controls, professional audits, or guarantees that a transaction or contract is safe.

## What this project covers

- Threat modeling for AI agents that use tools, APIs, wallets, and blockchain RPC endpoints.
- Human-in-the-loop transaction review and wallet permission hygiene.
- Practical smart contract review checklists.
- Reusable templates for documenting transaction and security reviews.
- Learning resources for responsible Web3 security research.

## Principles

1. **Human approval before irreversible actions.** An agent should prepare and explain a transaction, not silently sign or broadcast it.
2. **Least privilege.** Give agents only the tools, accounts, permissions, and spending limits they need.
3. **Verify independently.** Confirm chain IDs, addresses, contract source, calldata, token approvals, and simulation results using trusted sources.
4. **Protect secrets.** Never put seed phrases, private keys, or access tokens in prompts, logs, source control, or issue reports.
5. **Fail safely.** If transaction details are ambiguous, simulation fails, or a contract cannot be verified, stop and request human review.
6. **Responsible disclosure.** Test only systems you own or are explicitly authorized to assess.

## Documentation

- [AI Agent Threat Model](docs/agent-threat-model.md)
- [Transaction Safety Checklist](docs/transaction-safety-checklist.md)
- [Smart Contract Review Checklist](docs/smart-contract-review-checklist.md)
- [Security Review Template](examples/transaction-review-template.md)
- [Case Study 01: Blocking an Unlimited Token Approval](case-studies/01-unlimited-token-approval.md)
- [Approval Guard: Offline Prototype](docs/approval-guard.md)
- [ERC-20 Guard: transfer, approve, transferFrom](docs/erc20-guard.md)
- [ERC-20 Risk Report: deterministic findings and priorities](docs/risk-report.md)
- [AI Agent Action Guard: offline tool-call preflight](docs/agent-action-guard.md)
- [Glossary](docs/glossary.md)
- [Learning Roadmap](docs/learning-roadmap.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## Runnable prototype

The repository includes an offline Python prototype that decodes a single ERC-20 approval and checks it against caller-supplied expectations.

- [Approval Guard documentation](docs/approval-guard.md)
- [Source code](tools/approval_guard.py)
- [Unit tests](tests/test_approval_guard.py)

Run it with Python 3.10+:

```bash
python tools/approval_guard.py examples/approval-guard-input.json
python -m unittest discover -s tests -v
```

The prototype never signs or broadcasts transactions. Its result is not an on-chain verification or a safety guarantee.


## AI agent action preflight

The repository also includes an offline policy checker for proposed agent tool calls:

```bash
python tools/agent_action_guard.py examples/agent-read-only-action.json
python tools/agent_action_guard.py examples/agent-state-changing-action.json
```

It distinguishes allowlisted read-only actions from state-changing actions that require human approval, and blocks credential-access proposals or suspected secret fields. It is a demonstration, not a runtime execution gateway; it never runs tools or signs transactions.

## Suggested workflow

1. Identify the agent, tools, wallet, chain, and trust boundaries.
2. Review the relevant threats in the threat model.
3. Prepare a transaction review using the checklist and template.
4. Independently verify the transaction details and simulate where possible.
5. Obtain explicit human approval before signing or broadcasting.
6. Record the outcome without storing secrets.

## Scope and limitations

This repository currently provides guidance and review templates. It does **not** provide a wallet, signing service, transaction simulator, automated scanner, formal verification engine, or audit certification. A completed checklist cannot prove the absence of vulnerabilities.

The content will evolve as examples, references, and practical tooling are added. Contributions should be reproducible, clearly scoped, and safe to test.

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. For suspected vulnerabilities in this repository, follow [SECURITY.md](SECURITY.md).

## License

Unless otherwise noted, this project is released under the [MIT License](LICENSE).
