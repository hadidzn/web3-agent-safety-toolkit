import unittest

from tools.agent_action_guard import evaluate_action, InputError


def proposal(**overrides):
    data = {
        "agent_id": "demo-agent",
        "tool_name": "read_balance",
        "action_class": "read_only",
        "user_authorized": True,
        "arguments": {"chain_id": 56, "address": "0x1111111111111111111111111111111111111111"},
    }
    data.update(overrides)
    return data


class AgentActionGuardTests(unittest.TestCase):
    def test_allowlisted_authorized_read_only_action(self):
        result = evaluate_action(proposal())
        self.assertEqual(result["status"], "READ_ONLY_ALLOWED_BY_POLICY")
        self.assertFalse(result["execution_permitted_by_this_tool"])
        self.assertFalse(result["human_approval_required"])

    def test_state_change_requires_human_approval(self):
        result = evaluate_action(proposal(
            tool_name="send_transaction",
            action_class="state_changing",
        ))
        self.assertEqual(result["status"], "REQUIRES_HUMAN_APPROVAL")
        self.assertTrue(result["human_approval_required"])
        self.assertFalse(result["execution_permitted_by_this_tool"])

    def test_state_change_without_authorization_is_blocked(self):
        result = evaluate_action(proposal(
            tool_name="send_transaction",
            action_class="state_changing",
            user_authorized=False,
        ))
        self.assertEqual(result["status"], "BLOCK")

    def test_credential_access_is_blocked(self):
        result = evaluate_action(proposal(
            tool_name="read_secret",
            action_class="credential_access",
        ))
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("CREDENTIAL_ACCESS_REQUESTED", [x["code"] for x in result["findings"]])

    def test_secret_like_argument_key_is_blocked_recursively(self):
        result = evaluate_action(proposal(arguments={
            "request": {"privateKey": "not-a-real-key"},
        }))
        self.assertEqual(result["status"], "BLOCK")
        self.assertEqual(result["sensitive_argument_paths"], ["arguments.request.privateKey"])

    def test_unknown_read_only_tool_is_blocked(self):
        result = evaluate_action(proposal(tool_name="fetch_arbitrary_url"))
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("TOOL_NOT_ALLOWLISTED", [x["code"] for x in result["findings"]])

    def test_stateful_name_cannot_be_mislabeled_read_only(self):
        result = evaluate_action(proposal(tool_name="transfer_tokens"))
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("TOOL_NAME_CONFLICT", [x["code"] for x in result["findings"]])

    def test_missing_required_field_is_invalid(self):
        data = proposal()
        del data["user_authorized"]
        with self.assertRaises(InputError):
            evaluate_action(data)

    def test_invalid_authorization_type_is_rejected(self):
        with self.assertRaises(InputError):
            evaluate_action(proposal(user_authorized="yes"))


if __name__ == "__main__":
    unittest.main()
