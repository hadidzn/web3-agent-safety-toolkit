# Web3 Transaction Safety Checklist

Use this checklist before an agent-assisted transaction. It is designed to support human review, not replace wallet security controls or independent technical verification.

## A. Request and intent

- [ ] The user's intended action is explicit.
- [ ] The action is within the agreed scope and policy.
- [ ] The agent has not inferred permission to spend or sign from unrelated instructions.
- [ ] The transaction is necessary; a read-only alternative is not sufficient.

## B. Network and destination

- [ ] Chain name and numeric chain ID are confirmed.
- [ ] The wallet/account address is correct.
- [ ] Recipient or contract address is verified from a trusted source.
- [ ] Contract source and deployment details are checked where applicable.
- [ ] The address is not copied solely from untrusted page content or token metadata.

## C. Transaction payload

- [ ] Native token value and token amount are correct.
- [ ] Token contract address and decimals are verified.
- [ ] Function name and decoded calldata match the user's intent.
- [ ] Parameters, recipient, deadline, slippage, and route are reviewed.
- [ ] Gas limit and fee fields are plausible for the network.
- [ ] No unexpected approval, delegate, permit, or callback is included.

## D. Allowances and permissions

- [ ] Existing token allowances are checked.
- [ ] Approval amount is limited to what is needed where practical.
- [ ] Spender contract address is verified.
- [ ] Unlimited approvals are avoided unless there is a documented reason.
- [ ] Revocation plan is understood.

## E. Simulation and independent checks

- [ ] A reputable simulation or dry-run was performed when available.
- [ ] Simulation assumptions and limitations are understood.
- [ ] Critical balances, nonce, and relevant contract state are checked.
- [ ] Important details are cross-checked independently.
- [ ] Any failed, unavailable, or contradictory check causes a pause.

## F. Human approval and execution

- [ ] The final transaction is displayed in human-readable form.
- [ ] Chain, account, recipient, value, fees, and decoded action are visible.
- [ ] The human explicitly approves the exact transaction.
- [ ] The transaction is revalidated if any parameter changes.
- [ ] The agent does not obtain or store the user's seed phrase or private key.

## G. After execution

- [ ] Transaction hash is recorded.
- [ ] Receipt status and emitted events are checked.
- [ ] Expected balance and allowance changes are verified.
- [ ] Unexpected results are documented and escalated.
- [ ] Sensitive information is excluded from records.

## Stop conditions

Do not sign or broadcast if the chain, destination, calldata, value, spender, or purpose is unclear; if verification or simulation produces unexplained warnings; or if the request exceeds the user's explicit authorization.

A passed checklist is not proof that a transaction is safe. Smart-contract behavior, market conditions, and chain state can change.
