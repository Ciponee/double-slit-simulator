# Service layer implementing the double-slit interface simulation.

from maths.complex_number import ComplexNumber
from maths.trigonometry import PI, cosinus, sinus

class DoubleSlitService:
    """
    Computes the light intensity interference pattern for a double-slit setup.
    """
    def __init__(self, wavelength: float, slit_distance: float, screen_distance: float) -> None:
        """
        Initialize the double-slit experiment parameters with validation.

        Args:
            wavelength (float): Wavelength of the light/wave in meters (lambda > 0).
            slit_distance (float): Distance between the two slits in meters (d > 0).
            screen_distance (float): Distance from slits to the screen in meters (L > 0).
            
        Raises:
            TypeError: If any parameter is not an int or a float (or is a bool).
            ValueError: If any parameter is less than or equal to zero.
        """
        self._validate_positive(wavelength)
        self._validate_positive(slit_distance)
        self._validate_positive(screen_distance)
        
        self.wavelength = float(wavelength)
        self.slit_distance = float(slit_distance)
        self.screen_distance = float(screen_distance)
        
    def _validate_positive(self, value: float) -> None:
        """
        Validate that a value is a strictly positive real number.

        Args:
            value (float): The numeric value to validate.
            
        Raises:
            TypeError: If value is not an int or a float (or is a bool).
            ValueError: If value is less than or equal to zero.
        """
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("Value must be a number")
        if value <= 0:
            raise ValueError("Value must be positive")
        
    def calculate_intensity_at(self, x: float) -> float:
        """
        Calculate the wave intensity at position x on the screen.

        Mathematical formulas:
            Distance from slit 1 and slit 2 to point x on the screen:
                r1 = sqrt(L^2 + (x - d / 2) ^ 2)
                r2 = sqrt(L^2 + (x + d / 2) ^ 2)
            Wave number:
                k = (2 * PI) / lambda
            Phase of each wave:
                phase1 = k * r1
                phase2 = k * r2
            Complex wave representation:
                wave1 = cos(phase1) + i * sin(phase1)
                wave2 = cos(phase2) + i * sin(phase2)
            Superposition principle:
                total_wave = wave1 + wave2
            Intensity
                I = |total_wave| ^ 2 = (Re ^ 2 + Im ^ 2)

        Args:
            x (float): Position on the screen in meters (0 is the center).

        Raises:
            TypeError: If x is not an int or a float (or is a bool).

        Returns:
            float: The resulting intensity |wave1 + wave2| ^ 2.
        """
        if not isinstance(x, (int, float)) or isinstance(x, bool):
            raise TypeError("x must be a number")
        
        r1 = (self.screen_distance ** 2 + (x - self.slit_distance / 2.0) ** 2) ** (1 / 2)
        r2 = (self.screen_distance ** 2 + (x + self.slit_distance / 2.0) ** 2) ** (1 / 2)
        
        k = (2.0 * PI) / self.wavelength
        phase1 = k * r1
        phase2 = k * r2
        
        wave1 = ComplexNumber(cosinus(phase1), sinus(phase1))
        wave2 = ComplexNumber(cosinus(phase2), sinus(phase2))
        
        total_wave = wave1 + wave2
        return abs(total_wave) ** 2
    
    def generate_pattern(self, screen_width: float, num_points: int) -> tuple[list[float], list[float]]:
        """
        Generate screen positions at corresponding light intensities.
        
        Sampling formulas:
            start = -screen_width / 2
            step = screen_width / (num_points - 1)
            x_i = start + i * step, for i = 0, 1, ..., num_points - 1
            I_i = calculate_intensity_at(x_i)

        Args:
            screen_width (float): Total width of the screen in meters (must be > 0)
            num_points (int): Number of points to sample (must be integer >= 2).

        Raises:
            TypeError: If screen_width is not a number.
            ValueError: If screen_width <= 0 or num_points is not an int >= 2.

        Returns:
            tuple[list[float], list[float]]: (positions, intensities)
        """
        self._validate_positive(screen_width)
        if not isinstance(num_points, int) or isinstance(num_points, bool) or num_points < 2:
            raise ValueError("num_points must be an integer >= 2")
        
        positions: list[float] = []
        intensities: list[float] = []
        step = screen_width / (num_points - 1)
        start = -screen_width / 2.0
        
        for i in range(num_points):
            x = start + i * step
            positions.append(x)
            intensities.append(self.calculate_intensity_at(x))
            
        return positions, intensities
        