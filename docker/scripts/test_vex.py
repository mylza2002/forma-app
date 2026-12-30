import json
import unittest

import vex


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.token = vex.fingerprint()
        self.findings = [(key, False) for key in vex.inventory()]

    def test_evidence(self):
        self.assertEqual(len(set(vex.inventory())), 176)
        self.assertEqual(json.loads((vex.ROOT / "docs/forma.vex.json").read_text()), vex.document())

    def test_no_implicit_acceptance(self):
        for approval in (None, "", "different"):
            self.assertFalse(vex.decision(self.findings, approval, vex.START))

    def test_only_known_unfixed(self):
        self.assertTrue(vex.decision(self.findings, self.token, vex.START))
        key = self.findings[0][0]
        self.assertFalse(vex.decision([(key, True)], self.token, vex.START))
        for i in range(5):
            changed = list(key)
            changed[i] = "changed"
            self.assertFalse(vex.decision(self.findings + [(tuple(changed), False)], self.token, vex.START))

    def test_expiry(self):
        self.assertFalse(vex.decision(self.findings, self.token, vex.END))

    def test_clean(self):
        self.assertTrue(vex.decision([], None, vex.END))


if __name__ == "__main__":
    unittest.main()
