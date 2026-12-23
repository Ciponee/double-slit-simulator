import math
import unittest
from maths.trigonometry import PI, sinus, cosinus

class TestTrigonometry(unittest.TestCase):
    """
    Precise unit test for custom sinus and cosinus Taylor series functions.
    """
    def test_sinus_values(self):
        """
        Test sinus approximation against math.sin across standard and large angles.
        """
        epsilon = 1e-5
        for x in (0, PI / 6, PI / 4, PI / 2, -PI / 3, 17, 1000.5):
            with self.subTest(x = x):
                self.assertAlmostEqual(sinus(x, epsilon), math.sin(x), delta = epsilon * 10)
                
    def test_cosinus_values(self):
        """
        Test cosinus approximation against math.cos across standard and large angles.
        """
        epsilon = 1e-5
        for x in (0, PI / 6, PI / 4, PI / 2, -PI / 3, 17, 1000.5):
            with self.subTest(x = x):
                self.assertAlmostEqual(cosinus(x, epsilon), math.cos(x), delta = epsilon * 10)
                
    def test_invalid_x_raises_type_error(self):
        """
        Test that passing invalid types for x raises TypeError.
        """
        for bad_value in ("abc", None, True, False, [1]):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "x must be a number"):
                    sinus(bad_value)
                with self.assertRaisesRegex(TypeError, "x must be a number"):
                    cosinus(bad_value)
                    
    def test_invalid_epsilon_raises_errors(self):
        """
        Test that passing invalid types or non-positive values for epsilon raises errors.
        """
        for bad_value in ("0.01", None, True, False):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "epsilon must be a number"):
                    sinus(1.0, bad_value)
                with self.assertRaisesRegex(TypeError, "epsilon must be a number"):
                    cosinus(1.0, bad_value)
        for non_positive in (0, -0.001, -5):
            with self.subTest(non_positive = non_positive):
                with self.assertRaisesRegex(ValueError, "epsilon must be positive"):
                    sinus(1.0, non_positive)
                with self.assertRaisesRegex(ValueError, "epsilon must be positive"):
                    cosinus(1.0, non_positive)
                    

if __name__ == "__main__":
    unittest.main()