import unittest

from tools.approval_guard import InputError, decode_approve, evaluate


TOKEN = "0x1111111111111111111111111111111111111111"
SPENDER = "0x2222222222222222222222222222222222222222"
OTHER = "0x3333333333333333333333333333333333333333"


def calldata(spender: str, amount: int) -> str:
    return "0x095ea7b3" + ("0" * 24) + spender[2:].lower() + format(amount, "064x")


def document(amount: int = 100, **overrides):
    value = {
        "chain_id": 56,
        "expected_chain_id": 56,
        "token_address": TOKEN,
        "expected_token_address": TOKEN,
        "expected_spender_address": SPENDER,
        "intended_amount_raw": 100,
        "calldata": calldata(SPENDER, amount),
    }
    value.update(overrides)
    return value


class DecodeTests(unittest.TestCase):
    def test_decodes_approve(self):
        spender, amount = decode_approve(calldata(SPENDER, 123))
        self.assertEqual(spender, SPENDER)
        self.assertEqual(amount, 123)

    def test_rejects_wrong_selector(self):
        with self.assertRaises(InputError):
            decode_approve("0x12345678" + "0" * 128)

    def test_rejects_truncated_calldata(self):
        with self.assertRaises(InputError):
            decode_approve("0x095ea7b3")


class PolicyTests(unittest.TestCase):
    def test_bounded_matching_allowance_requires_human_approval(self):
        result = evaluate(document())
        self.assertEqual(result["status"], "READY_FOR_HUMAN_APPROVAL")
        self.assertFalse(result["signing_permitted_by_this_tool"])

    def test_excessive_allowance_requires_review(self):
        result = evaluate(document(amount=101))
        self.assertEqual(result["status"], "REVIEW")
        self.assertIn("ALLOWANCE_EXCEEDS_INTENDED_AMOUNT", result["findings"])

    def test_allowance_below_intended_amount_requires_review(self):
        result = evaluate(document(amount=99))
        self.assertEqual(result["status"], "REVIEW")
        self.assertIn("ALLOWANCE_BELOW_INTENDED_AMOUNT", result["findings"])

    def test_spender_mismatch_blocks(self):
        result = evaluate(document(calldata=calldata(OTHER, 100)))
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("SPENDER_MISMATCH", result["findings"])

    def test_chain_mismatch_blocks(self):
        result = evaluate(document(chain_id=1))
        self.assertEqual(result["status"], "BLOCK")

    def test_token_mismatch_blocks(self):
        result = evaluate(document(token_address=OTHER))
        self.assertEqual(result["status"], "BLOCK")

    def test_zero_allowance_requires_review(self):
        result = evaluate(document(amount=0, intended_amount_raw=0))
        self.assertEqual(result["status"], "REVIEW")
        self.assertIn("ZERO_ALLOWANCE", result["findings"])


if __name__ == "__main__":
    unittest.main()
