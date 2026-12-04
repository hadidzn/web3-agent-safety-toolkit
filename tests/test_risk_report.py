import unittest

from tools.risk_report import build_report, render_markdown

TOKEN = "0x1111111111111111111111111111111111111111"
RECIPIENT = "0x2222222222222222222222222222222222222222"
OTHER = "0x3333333333333333333333333333333333333333"


def word_address(address):
    return "0" * 24 + address[2:].lower()


def transfer_calldata(recipient, amount):
    return "0xa9059cbb" + word_address(recipient) + format(amount, "064x")


def document(recipient=RECIPIENT, amount=100, expected=RECIPIENT):
    return {
        "chain_id": 56,
        "expected_chain_id": 56,
        "token_address": TOKEN,
        "expected_token_address": TOKEN,
        "expected_recipient_address": expected,
        "intended_amount_raw": 100,
        "calldata": transfer_calldata(recipient, amount),
    }


class RiskReportTests(unittest.TestCase):
    def test_matching_transaction_has_low_priority_and_no_findings(self):
        report = build_report(document())
        self.assertEqual(report["status"], "READY_FOR_HUMAN_APPROVAL")
        self.assertEqual(report["review_priority"], "LOW")
        self.assertEqual(report["findings"], [])
        self.assertFalse(report["signing_permitted_by_this_tool"])

    def test_recipient_mismatch_is_high_priority(self):
        report = build_report(document(recipient=RECIPIENT, expected=OTHER))
        self.assertEqual(report["status"], "BLOCK")
        self.assertEqual(report["review_priority"], "HIGH")
        self.assertEqual(report["findings"][0]["severity"], "HIGH")
        self.assertIn("Stop.", report["findings"][0]["recommended_action"])

    def test_amount_above_intent_is_review_finding(self):
        report = build_report(document(amount=101))
        self.assertEqual(report["status"], "REVIEW")
        self.assertEqual(report["review_priority"], "MEDIUM")
        self.assertEqual(report["findings"][0]["code"], "AMOUNT_EXCEEDS_INTENDED")

    def test_markdown_render_includes_limitations(self):
        rendered = render_markdown(build_report(document()))
        self.assertIn("# ERC-20 Transaction Risk Report", rendered)
        self.assertIn("not proof of safety", rendered)
        self.assertIn("Signing permitted by this tool", rendered)


if __name__ == "__main__":
    unittest.main()
