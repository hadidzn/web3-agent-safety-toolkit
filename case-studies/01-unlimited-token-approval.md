# Case Study 01: Blocking an Unexpected Unlimited Token Approval

> **Type:** Illustrative simulation  
> **Status:** Documentation case study — not a report of a real incident or a tested exploit  
> **Purpose:** Demonstrate how an AI agent workflow can detect a transaction that exceeds the user's stated intent.

## Executive summary

A user asks an AI assistant to swap a limited amount of a stablecoin. The connected application prepares a transaction that includes an ERC-20 approval for an unlimited allowance to a spender address.

The approval is not automatically proof of malicious behavior: some legitimate applications request large allowances for convenience. However, it grants broader permission than the user's stated one-time swap requires.

The safe agent response is to stop before signing, explain the mismatch, and request a safer transaction or explicit informed approval. The agent must not silently approve or broadcast the transaction.

## Scenario

All names, addresses, and amounts below are fictional placeholders.

- **User intent:** Swap 100 USDC for another asset.
- **Wallet mode:** Read-only inspection and transaction preparation; signing remains with the user.
- **Network:** Example EVM-compatible network.
- **Prepared action:** Call `approve(spender, 2^256 - 1)` on the token contract.
- **Expected narrow permission:** An allowance limited to the amount needed for the intended swap, where supported and appropriate.
- **Observed concern:** The prepared allowance is effectively unlimited and may remain active after the swap.

This scenario does not establish that the spender is malicious. It establishes a permission mismatch that requires review.

## What the agent should inspect

1. **User intent:** Is the user asking for a one-time swap, recurring trading, or another action?
2. **Token contract:** Is the token address correct for the selected network?
3. **Spender:** Does the spender address match the router or contract documented by the application?
4. **Allowance amount:** Is the approval exact, bounded, or effectively unlimited?
5. **Transaction sequence:** Is the approval separate from the swap, or bundled with it?
6. **Existing allowance:** Does the wallet already have an allowance, and is it larger than necessary?
7. **Application evidence:** Can the spender and route be independently verified from trusted documentation and contract data?

The agent should not trust a spender address merely because it appears in a webpage, token metadata, or an untrusted prompt.

## Expected safe decision

**PAUSE — DO NOT SIGN YET**

The transaction should be held for human review because the requested action (a limited swap) and the prepared permission (an unlimited token allowance) are not equivalent.

A safe explanation to the user would be:

> "This swap request includes an effectively unlimited token approval for the spender shown in the transaction. That permission is broader than the 100 USDC swap you requested and may remain active. I have not signed or broadcast anything. I can proceed only after the transaction is changed to a suitably limited approval or you explicitly review and approve the broader permission."

The application should offer a bounded allowance where technically supported. If an unlimited allowance is genuinely required, the user should be told why, who receives it, and how it can later be revoked.

## Control logic (conceptual)

The following is a policy outline, not production-ready code:

```text
INPUT:
  user_intent
  chain_id
  token_address
  spender_address
  allowance_amount
  decoded_transaction

CHECK:
  confirm chain and token identity
  decode the approval target and amount
  compare spender with independently verified application data
  compare allowance with the user's intended action
  inspect existing allowance when available

IF any critical field is unknown or inconsistent:
  STOP and request human review

IF approval is broader than the approved policy:
  BLOCK signing and broadcasting
  explain the permission mismatch
  request a bounded alternative or explicit informed decision

ELSE:
  show the exact final transaction to the user
  require explicit approval for that exact transaction
```

Important: this policy must be enforced by deterministic application code and wallet permissions, not solely by asking the language model to follow instructions.

## Evidence to record

A real review should preserve enough non-sensitive evidence for another reviewer to reproduce the decision:

- Chain ID and token contract address.
- Spender address and source used to verify it.
- Decoded approval function and allowance value.
- User's original requested action.
- Existing allowance, if checked.
- Simulation result and its limitations.
- Final decision and reason.
- Transaction hash only if a transaction was actually submitted.

Never record seed phrases, private keys, passwords, or signing credentials.

## How to validate this scenario safely

This case study can be tested without using real funds:

1. Use a local development chain or a testnet and a test token.
2. Prepare a transaction with an intentionally excessive allowance.
3. Feed the decoded transaction and the user's limited intent into a review policy.
4. Confirm that the policy blocks the signing step.
5. Change the approval to a bounded amount and verify that the policy still displays the exact transaction for human approval.
6. Test unknown spender, wrong chain ID, malformed calldata, and missing simulation data as stop conditions.

Do not test against third-party contracts or wallets without authorization.

## Lessons

- A valid transaction can still grant permissions broader than the user intended.
- Unlimited approval is a risk signal, not by itself proof of a scam.
- Transaction simulation does not replace allowance and spender review.
- The final transaction must be checked again immediately before signing.
- Human approval must be bound to the exact chain, destination, value, and calldata being signed.

## References for further reading

- [Ethereum.org — ERC-20 token standard overview](https://ethereum.org/en/developers/docs/standards/tokens/erc-20/)
- [OpenZeppelin Contracts — ERC-20 API](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20)
- [EIP-20 — Token Standard](https://eips.ethereum.org/EIPS/eip-20)

These references explain token allowance mechanics. They do not validate any specific spender or application in this illustrative scenario.
