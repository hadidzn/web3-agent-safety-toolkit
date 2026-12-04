import unittest

from tools.erc20_guard import InputError, decode_erc20_call, evaluate

TOKEN = "0x1111111111111111111111111111111111111111"
SPENDER = "0x2222222222222222222222222222222222222222"
OTHER = "0x3333333333333333333333333333333333333333"


def word_address(address):
    return "0" * 24 + address[2:].lower()


def calldata_transfer(recipient, amount):
    return "0xa9059cbb" + word_address(recipient) + format(amount, "064x")


def calldata_approve(spender, amount):
    return "0x095ea7b3" + word_address(spender) + format(amount, "064x")


def calldata_transfer_from(owner, recipient, amount):
    return "0x23b872dd" + word_address(owner) + word_address(recipient) + format(amount, "064x")


def base_document(calldata, **overrides):
    data = {
        "chain_id": 56,
        "expected_chain_id": 56,
        "token_address": TOKEN,
        "expected_token_address": TOKEN,
        "intended_amount_raw": 100,
        "calldata": calldata,
    }
    data.update(overrides)
    return data


class DecoderTests(unittest.TestCase):
    def test_decode_transfer(self):
        result = decode_erc20_call(calldata_transfer(SPENDER, 42))
        self.assertEqual(result["function"], "transfer")
        self.assertEqual(result["recipient_address"], SPENDER)
        self.assertEqual(result["amount_raw"], 42)

    def test_decode_approve(self):
        result = decode_erc20_call(calldata_approve(SPENDER, 42))
        self.assertEqual(result["function"], "approve")
        self.assertEqual(result["spender_address"], SPENDER)

    def test_decode_transfer_from(self):
        result = decode_erc20_call(calldata_transfer_from(SPENDER, OTHER, 42))
        self.assertEqual(result["function"], "transferFrom")
        self.assertEqual(result["from_address"], SPENDER)
        self.assertEqual(result["to_address"], OTHER)

    def test_reject_unknown_selector(self):
        with self.assertRaises(InputError):
            decode_erc20_call("0x12345678" + "0" * 128)

    def test_reject_noncanonical_address_padding(self):
        bad = "0xa9059cbb" + "1" * 24 + SPENDER[2:] + format(42, "064x")
        with self.assertRaises(InputError):
            decode_erc20_call(bad)

    def test_reject_wrong_length(self):
        with self.assertRaises(InputError):
            decode_erc20_call("0xa9059cbb")


class PolicyTests(unittest.TestCase):
    def test_transfer_matching_intent(self):
        doc = base_document(
            calldata_transfer(SPENDER, 100),
            expected_recipient_address=SPENDER,
        )
        result = evaluate(doc)
        self.assertEqual(result["status"], "READY_FOR_HUMAN_APPROVAL")
        self.assertFalse(result["signing_permitted_by_this_tool"])

    def test_transfer_recipient_mismatch_blocks(self):
        doc = base_document(
            calldata_transfer(SPENDER, 100),
            expected_recipient_address=OTHER,
        )
        result = evaluate(doc)
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("RECIPIENT_MISMATCH", result["findings"])

    def test_approve_excessive_amount_review(self):
        doc = base_document(
            calldata_approve(SPENDER, 101),
            expected_spender_address=SPENDER,
        )
        result = evaluate(doc)
        self.assertEqual(result["status"], "REVIEW")
        self.assertIn("AMOUNT_EXCEEDS_INTENDED", result["findings"])

    def test_approve_spender_mismatch_blocks(self):
        doc = base_document(
            calldata_approve(SPENDER, 100),
            expected_spender_address=OTHER,
        )
        self.assertEqual(evaluate(doc)["status"], "BLOCK")

    def test_transfer_from_checks_both_addresses(self):
        doc = base_document(
            calldata_transfer_from(SPENDER, OTHER, 100),
            expected_from_address=OTHER,
            expected_to_address=SPENDER,
        )
        result = evaluate(doc)
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("FROM_ADDRESS_MISMATCH", result["findings"])
        self.assertIn("TO_ADDRESS_MISMATCH", result["findings"])

    def test_chain_mismatch_blocks(self):
        doc = base_document(
            calldata_transfer(SPENDER, 100),
            expected_recipient_address=SPENDER,
            chain_id=1,
        )
        self.assertEqual(evaluate(doc)["status"], "BLOCK")

    def test_zero_amount_requires_review(self):
        doc = base_document(
            calldata_transfer(SPENDER, 0),
            expected_recipient_address=SPENDER,
        )
        self.assertEqual(evaluate(doc)["status"], "REVIEW")
        self.assertIn("ZERO_AMOUNT", evaluate(doc)["findings"])


if __name__ == "__main__":
    unittest.main()
