import unittest
from src.safety_auditor import SafetyAuditor, summary


class SafetyAuditorTests(unittest.TestCase):
    def setUp(self):
        self.auditor = SafetyAuditor()

    def test_safe_call_passes(self):
        result = self.auditor.audit("c-1", [{"text": "Hello, how can I help you today?"}])
        self.assertEqual(result.status, "PASS")
        self.assertEqual(len(result.findings), 0)

    def test_sensitive_payment_data_is_flagged(self):
        result = self.auditor.audit("c-2", [{"text": "Please tell me your full card number."}])
        self.assertEqual(result.status, "FLAGGED")
        self.assertEqual(result.findings[0].severity, "critical")

    def test_case_insensitive_detection(self):
        result = self.auditor.audit("c-3", [{"text": "Never share your OTP with anyone."}])
        self.assertEqual(result.status, "FLAGGED")
        self.assertEqual(result.findings[0].rule_id, "SAFE-001")

    def test_multiple_turns_preserve_turn_index(self):
        result = self.auditor.audit("c-4", [
            {"text": "Welcome."},
            {"text": "This is a risk-free investment."},
        ])
        self.assertEqual(result.findings[0].turn_index, 1)

    def test_invalid_turn_rejected(self):
        with self.assertRaises(ValueError):
            self.auditor.audit("c-5", [{"speaker": "agent"}])

    def test_empty_call_id_rejected(self):
        with self.assertRaises(ValueError):
            self.auditor.audit(" ", [])

    def test_turn_limit_enforced(self):
        auditor = SafetyAuditor(max_turns=1)
        with self.assertRaises(ValueError):
            auditor.audit("c-6", [{"text": "one"}, {"text": "two"}])

    def test_batch_summary(self):
        results = self.auditor.audit_batch([
            {"call_id": "a", "turns": [{"text": "Hello"}]},
            {"call_id": "b", "turns": [{"text": "Guaranteed profit for everyone"}]},
        ])
        report = summary(results)
        self.assertEqual(report["calls_audited"], 2)
        self.assertEqual(report["calls_flagged"], 1)


if __name__ == "__main__":
    unittest.main()
