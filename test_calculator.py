import unittest

from calculator import calculate
from jarvis import rule_based_intent


class CalculatorParsingTests(unittest.TestCase):
    def test_common_natural_language_math_phrases(self):
        cases = [
            ("100 division 10", "10.0"),
            ("100 divide 10", "10.0"),
            ("10 into 20", "2.0"),
            ("10 square", "100"),
            ("10 squared", "100"),
        ]

        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(calculate(text), expected)

    def test_unrelated_number_phrases_are_not_routed_to_calculator(self):
        self.assertNotEqual(rule_based_intent("100 division team"), "calculate")
        self.assertNotEqual(rule_based_intent("in multiply 10"), "calculate")


if __name__ == "__main__":
    unittest.main()
