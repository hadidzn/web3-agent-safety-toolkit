# Smart Contract Review Checklist

This checklist is a structured starting point for manual review. It is not a substitute for a professional audit, formal verification, or testing by qualified reviewers.

## 1. Scope and build

- [ ] Exact repository, commit, compiler version, and deployed address are recorded.
- [ ] The reviewed source corresponds to deployed bytecode where verification is possible.
- [ ] Dependencies, imported libraries, and build configuration are identified.
- [ ] Intended invariants and privileged roles are documented.

## 2. Access control

- [ ] Owner, admin, operator, pauser, upgrader, and role-management paths are identified.
- [ ] Initialization and re-initialization are protected.
- [ ] Privileged functions enforce the intended authorization.
- [ ] Ownership and role transfer procedures are safe.
- [ ] Emergency controls cannot be abused to seize funds or permanently lock users without clear justification.

## 3. External calls and state

- [ ] External calls are reviewed for reentrancy and unexpected callbacks.
- [ ] State changes follow checks-effects-interactions where applicable.
- [ ] Return values and failure conditions are handled correctly.
- [ ] Low-level calls and delegatecall targets are constrained and understood.
- [ ] DoS risks from loops, unbounded arrays, and reverting recipients are considered.

## 4. Arithmetic and accounting

- [ ] Solidity version and arithmetic semantics are understood.
- [ ] Integer division, rounding, precision, and decimal conversions are reviewed.
- [ ] Balance and share accounting preserve documented invariants.
- [ ] Fee calculations and edge cases are tested.
- [ ] Token behavior assumptions are explicit (fee-on-transfer, rebasing, non-standard return values).

## 5. Tokens, approvals, and signatures

- [ ] Approval flows use the intended spender and amount.
- [ ] Signature validation checks signer, nonce, deadline, and domain separation.
- [ ] Replay across chains or contracts is considered.
- [ ] Permit and meta-transaction flows are reviewed.
- [ ] Arbitrary token or asset addresses cannot bypass intended controls.

## 6. Oracles and economic assumptions

- [ ] Oracle source, freshness, decimals, and failure behavior are checked.
- [ ] Manipulation resistance and liquidity assumptions are considered.
- [ ] Slippage, liquidation, and flash-loan interactions are reviewed where relevant.
- [ ] Economic attacks are considered in addition to code-level bugs.

## 7. Upgradeability and deployment

- [ ] Proxy type, implementation, admin, and upgrade authorization are identified.
- [ ] Storage layout compatibility is checked.
- [ ] Initializers and implementation locking are reviewed.
- [ ] Deployment scripts and constructor/initializer parameters are verified.
- [ ] Upgrade and emergency procedures are documented.

## 8. Tests and evidence

- [ ] Unit tests cover normal and boundary cases.
- [ ] Negative tests cover unauthorized and invalid inputs.
- [ ] Invariants and fuzz tests are considered for critical accounting.
- [ ] Findings include affected code, preconditions, impact, and reproducible evidence.
- [ ] Severity reflects realistic exploitability and impact, not just theoretical possibility.

## Review record

Record the repository and commit, contract addresses, compiler settings, tools used, assumptions, findings, limitations, and unresolved questions. Never claim a contract is secure solely because it passes this checklist.
