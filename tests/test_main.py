import subprocess
import sys
import unittest

from main import add, calculate, divide, evaluate_expression, integrate, multiply, parse_number, subtract


class CalculatorTests(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_subtract(self):
        self.assertEqual(subtract(10, 4), 6)

    def test_multiply(self):
        self.assertEqual(multiply(3, 7), 21)

    def test_divide(self):
        self.assertEqual(divide(8, 2), 4)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(8, 0)

    def test_calculate_with_operator(self):
        self.assertEqual(calculate(6, "*", 5), 30)

    def test_calculate_invalid_operator(self):
        with self.assertRaises(ValueError):
            calculate(6, "%", 5)

    def test_parse_number(self):
        self.assertEqual(parse_number("3.5"), 3.5)

    def test_parse_number_invalid(self):
        with self.assertRaises(ValueError):
            parse_number("abc")

    def test_evaluate_expression(self):
        self.assertEqual(evaluate_expression("x**2 + 1", 3), 10)

    def test_integrate_polynomial(self):
        self.assertAlmostEqual(integrate("x**2", 0, 1), 1 / 3, places=3)

    def test_integrate_with_trig_function(self):
        self.assertAlmostEqual(integrate("sin(x)", 0, 3.141592653589793), 2, places=3)

    def test_cli_arguments(self):
        result = subprocess.run(
            [sys.executable, "main.py", "2", "+", "3"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "5")


if __name__ == "__main__":
    unittest.main()
