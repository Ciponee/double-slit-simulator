import unittest
from services.double_slit_service import DoubleSlitService

class TestDoubleSlitService(unittest.TestCase):
    """
    Unit and integration tests for DoubleSlitService using custom maths.
    """
    
    def setUp(self):
        """
        Initialize a standard green-light double-slit setup before each test.
        """
        self.sim = DoubleSlitService(wavelength=500e-9, slit_distance=0.1e-3, screen_distance=1.0)
        
    def test_invalid_init_parameters(self):
        """
        Test that invalid types or non-positive parameters raise appropriate errors.
        """
        for bad_type in ("abc", None, True, False):
            with self.subTest(bad_type = bad_type):
                with self.assertRaisesRegex(TypeError, "Value must be a number"):
                    DoubleSlitService(bad_type, 1.0, 1.0)
                with self.assertRaisesRegex(TypeError, "Value must be a number"):
                    DoubleSlitService(1.0, bad_type, 1.0)
                with self.assertRaisesRegex(TypeError, "Value must be a number"):
                    DoubleSlitService(1.0, 1.0, bad_type)
        
        for non_positive in (0, -0.5, -10):
            with self.subTest(non_positive = non_positive):
                with self.assertRaisesRegex(ValueError, "Value must be positive"):
                    DoubleSlitService(non_positive, 1.0, 1.0)
                with self.assertRaisesRegex(ValueError, "Value must be positive"):
                    DoubleSlitService(1.0, non_positive, 1.0)
                with self.assertRaisesRegex(ValueError, "Value must be positive"):
                    DoubleSlitService(1.0, 1.0, non_positive)
                    
    def test_center_is_constructive_maximum(self):
        """
        Test that x = 0 yields maximum constructive interference.
        """
        intensity = self.sim.calculate_intensity_at(0)
        self.assertAlmostEqual(intensity, 4.0, delta=1e-4)
        
    def test_invalid_x_raises_type_error(self):
        """
        Test that passing a non-numeric x position raises TypeError.
        """
        for bad_x in ("center", None, True, [0]):
            with self.subTest(bad_x = bad_x):
                with self.assertRaisesRegex(TypeError, "x must be a number"):
                    self.sim.calculate_intensity_at(bad_x)
                    
    def test_generate_pattern_valid(self):
        """
        Test generating a symmetric interference pattern with expected endpoints.
        """
        positions, intensities = self.sim.generate_pattern(screen_width=0.02, num_points=5)
        self.assertEqual(len(positions), 5)
        self.assertEqual(len(intensities), 5)
        self.assertAlmostEqual(positions[0], -0.01)
        self.assertAlmostEqual(positions[2], 0.0)
        self.assertAlmostEqual(positions[4], 0.01)
        self.assertAlmostEqual(intensities[2], 4.0, delta=1e-4)
        self.assertAlmostEqual(intensities[0], intensities[4], delta=1e-4)
        
    def test_generate_pattern_invalid(self):
        """
        Test that invalid screen_width or num_points raise appropriate errors.
        """
        with self.assertRaisesRegex(TypeError, "Value must be a number"):
            self.sim.generate_pattern("wide", 10)
        with self.assertRaisesRegex(ValueError, "Value must be positive"):
            self.sim.generate_pattern(-1.0, 10)
        with self.assertRaisesRegex(ValueError, "num_points must be an integer >= 2"):
            self.sim.generate_pattern(0.02, 1)
        with self.assertRaisesRegex(ValueError, "num_points must be an integer >= 2"):
            self.sim.generate_pattern(0.02, True)
        with self.assertRaisesRegex(ValueError, "num_points must be an integer >= 2"):
            self.sim.generate_pattern(0.02, 5.5)
            
if __name__ == "__main__":
    unittest.main()