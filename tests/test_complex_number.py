import unittest
from maths.complex_number import ComplexNumber

class TestComplexNumber(unittest.TestCase):
    """
    Precise unit tests covering normal cases, edge cases, and exceptions for ComplexNumber.
    """
    def test_init_defaults_and_valid_values(self):
        """
        Test initialization with default values, integers, and floats.
        """
        z_default = ComplexNumber()
        self.assertEqual(z_default.real, 0.0)
        self.assertEqual(z_default.imag, 0.0)
        
        z_int = ComplexNumber(3, -4)
        self.assertEqual(z_int.real, 3)
        self.assertEqual(z_int.imag, -4)
        
        z_float = ComplexNumber(1.5, 2.75)
        self.assertAlmostEqual(z_float.real, 1.5)
        self.assertAlmostEqual(z_float.imag, 2.75)
        
    def test_init_invalid_real_raises_type_error(self):
        """
        Test that passing invalid types for the real part raises TypeError.
        """
        for bad_value in ("abc", None, True, False, [1], {"a": 1}, ComplexNumber(1, 1)):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "real must be a number"):
                    ComplexNumber(bad_value, 0)
                    
    def test_init_invalid_imag_raises_type_error(self):
        """
        Test that passing invalid types for the imaginary part raises TypeError.
        """
        for bad_value in ("def", None, True, False, [2], {"b": 2}, ComplexNumber(1, 1)):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "imag must be a number"):
                    ComplexNumber(0, bad_value)

    def test_str_all_branches(self):
        """
        Test human-readable string formatting across all sign and zero combinations.
        """
        self.assertEqual(str(ComplexNumber(0, 0)), "0")                
        self.assertEqual(str(ComplexNumber(3, 0)), "3")     
        self.assertEqual(str(ComplexNumber(-3.5, 0)), "-3.5")                
        self.assertEqual(str(ComplexNumber(0, 4)), "4i")                
        self.assertEqual(str(ComplexNumber(0, -2)), "-2i")                
        self.assertEqual(str(ComplexNumber(5, 1)), "5+1i")                
        self.assertEqual(str(ComplexNumber(1, -4)), "1-4i")
        
    def test_repr(self):
        """
        Test unambiguous debug string representation.
        """
        self.assertEqual(repr(ComplexNumber()), "ComplexNumber(0.0, 0.0)")
        self.assertEqual(repr(ComplexNumber(4, -1)), "ComplexNumber(4, -1)")
        
    def test_add_valid(self):
        """
        Test addition with another ComplexNumber, int, and float.
        """
        z1 = ComplexNumber(3.1, 4.2)
        z2 = ComplexNumber(1.9, -2.2)
        
        res = z1 + z2
        self.assertAlmostEqual(res.real, 5.0)
        self.assertAlmostEqual(res.imag, 2.0)
        
        res_int = z1 + 2
        self.assertAlmostEqual(res_int.real, 5.1)
        self.assertAlmostEqual(res_int.imag, 4.2)
        
        res_float = z1 + 0.5
        self.assertAlmostEqual(res_float.real, 3.6)
        self.assertAlmostEqual(res_float.imag, 4.2)
        
    def test_add_invalid_raises_type_error(self):
        """
        Test that adding an unsupported type raises TypeError.
        """
        z = ComplexNumber(1, 2)
        for bad_value in ("2", None, [1, 2], {"real": 1}):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "Unsupported type for addition"):
                    _ = z + bad_value
                    
    def test_sub_valid(self):
        """
        Test subtraction with another ComplexNumber, int, and float.
        """
        z1 = ComplexNumber(3, 4)
        z2 = ComplexNumber(1, -2)
        self.assertEqual(z1 - z2, ComplexNumber(2, 6))
        self.assertEqual(z1 - 1, ComplexNumber(2, 4))
        self.assertAlmostEqual(z1 - 0.5, ComplexNumber(2.5, 4))
        
    def test_sub_invalid_raises_type_error(self):
        """
        Test that subtracting an unsupported type raises TypeError.
        """
        z = ComplexNumber(1, 2)
        for bad_value in ("2", None, [1, 2], {"imag": 2}):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "Unsupported type for subtraction"):
                    _ = z - bad_value
                    
    def test_mul_valid(self):
        """
        Test multiplication with another ComplexNumber, zero, negative int, and float.
        """
        z1 = ComplexNumber(1, 2)
        z2 = ComplexNumber(3, 4)
        self.assertEqual(z1 * z2, ComplexNumber(-5, 10))
        self.assertEqual(z1 * 0, ComplexNumber())
        self.assertEqual(z1 * -2, ComplexNumber(-2, -4))
        self.assertAlmostEqual(z1 * 1.5, ComplexNumber(1.5, 3.0))
        
    def test_mul_invalid_raises_type_error(self):
        """
        Test that multiplying by an unsupported type raises TypeError.
        """
        z = ComplexNumber(1, 2)
        for bad_value in ("3", None, [1, 2], {"a" : 3}):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "Unsupported type for multiplication"):
                    _ = z * bad_value
    
    def test_truediv_valid(self):
        """
        Test division with another ComplexNumber, int, and float.
        """
        z1 = ComplexNumber(1, 2)
        z2 = ComplexNumber(3, 4)
        res = z1 / z2
        self.assertAlmostEqual(res.real, 0.44) # (3 + 8) / 25
        self.assertAlmostEqual(res.imag, 0.08) # (6 - 4) / 25
        self.assertAlmostEqual(z1 / 2, ComplexNumber(0.5, 1.0))
        self.assertAlmostEqual(z1 / 0.5, ComplexNumber(2.0, 4.0))
    
    def test_truediv_invalid_raises_zero_division_error(self):
        """
        Test that dividing by 0, 0.0, or ComplexNumber(0, 0) raises ZeroDivisionError.
        """
        z = ComplexNumber(1, 2)
        with self.assertRaisesRegex(ZeroDivisionError, "Cannot divide by zero"):
            _ = z / 0
        with self.assertRaisesRegex(ZeroDivisionError, "Cannot divide by zero"):
            _ = z / 0.0
        with self.assertRaisesRegex(ZeroDivisionError, "Cannot divide by zero"):
            _ = z / ComplexNumber()
            
    def test_truediv_invalid_raises_type_error(self):
        """
        Test that dividing by an unsupported type raises TypeError.
        """
        z = ComplexNumber(1, 2)
        for bad_value in ("4", None, [1, 2], {"b": 4}):
            with self.subTest(bad_value = bad_value):
                with self.assertRaisesRegex(TypeError, "Unsupported type for division"):
                    _ = z / bad_value
                    
    def test_abs(self):
        """
        Test calculation of the magnitude (modulus) for zero, positive, and negative parts.
        """
        self.assertAlmostEqual(abs(ComplexNumber()), 0.0)
        self.assertAlmostEqual(abs(ComplexNumber(3, 4)), 5.0)
        self.assertAlmostEqual(abs(ComplexNumber(-3, -4)), 5.0)
        self.assertAlmostEqual(abs(ComplexNumber(1, 1)), 2 ** 0.5)
        self.assertAlmostEqual(abs(ComplexNumber(-1, -1)), 2 ** 0.5)
        
    def test_eq(self):
        """
        Test equality comparisons with ComplexNumber, real numbers, and other types.
        """
        self.assertTrue(ComplexNumber() == 0)
        self.assertTrue(ComplexNumber(1, 2) == ComplexNumber(1, 2))
        self.assertFalse(ComplexNumber(1, 2) == ComplexNumber(1, 5))
        self.assertFalse(ComplexNumber(1, 2) == ComplexNumber(5, 2))
        self.assertTrue(ComplexNumber(2, 0) == 2)
        self.assertTrue(ComplexNumber(2.0, 0) == 2)
        self.assertFalse(ComplexNumber(2, 1) == 2)
        self.assertFalse(ComplexNumber(2, 0) == "2")
        self.assertFalse(ComplexNumber(2, 0) == None)
        

if __name__ == "__main__":
    unittest.main()
        
                        