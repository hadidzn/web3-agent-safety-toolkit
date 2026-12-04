# AI Agent Action Guard

An offline preflight policy for proposed AI-agent tool calls. It checks whether an action is within a small read-only allowlist, whether explicit user authorization was recorded, whether the action is state-changing, and whether argument field names appear to contain secrets.

This is a **policy demonstration**, not a runtime permission gateway. It does not intercept or execute an agent's tool calls.

## Run

From the repository root:

```bash
python tools/agent_action_guard.py examples/agent-read-only-action.json
python tools/agent_action_guard.py examples/agent-state-changing-action.json
python -m unittest discover -s tests -v
```

## Input fields

- `agent_id`: identifier for the proposing agent.
- `tool_name`: proposed tool identifier.
- `action_class`: `read_only`, `state_changing`, or `credential_access`.
- `user_authorized`: boolean indicating whether the user explicitly authorized the proposed action.
- `arguments`: proposed tool arguments. Never include real secrets.

## Decision statuses

| Status | Meaning |
|---|---|
| `READ_ONLY_ALLOWED_BY_POLICY` | Tool is on the built-in read-only allowlist and authorization is recorded. This does not execute the tool. |
| `REQUIRES_HUMAN_APPROVAL` | State-changing action is explicitly authorized but still requires fresh human approval of exact parameters. |
| `BLOCK` | Missing authorization, unknown tool, credential access, suspected secret field, or tool-name/action-class conflict. |
| `INVALID_INPUT` | Input is malformed or missing required fields. |

## Built-in read-only tool names

- `read_balance`
- `get_transaction`
- `get_allowance`
- `simulate_transaction`
- `read_contract`

This list is intentionally small. Review the actual implementation and permissions of each tool before trusting it. Do not treat a tool as read-only based on its name alone.

## Safety boundary

- The guard never executes, signs, broadcasts, or modifies anything.
- State-changing actions are never marked executable by this tool, even when `user_authorized` is true.
- Human approval must be performed in the actual application or wallet, against the exact final parameters.
- The classification and authorization fields are supplied by the caller and can be inaccurate or malicious.
- Secret detection uses argument key names and cannot reliably identify secrets hidden in arbitrary text values.
- The report is a local policy decision, not a proof of tool safety or a substitute for runtime enforcement.
