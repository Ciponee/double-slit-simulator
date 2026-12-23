class ComplexNumber:
    """
    Represents a complex number of the form a+bi built from scratch.
    """
    def __init__(self, real: float = 0.0, imag: float = 0.0) -> None:
        """
        Initialize a complex number with real and imaginary parts.

        Args:
            real (float. optional): The real part of the complex number. Defaults to 0.0.
            imag (float, optional): The imaginary part of the complex number. Defaults to 0.0.

        Raises:
            TypeError: If real or imag is not a number (or is a bool).
        """
        if not isinstance(real, (int, float)) or isinstance(real, bool):
            raise TypeError("real must be a number")
        if not isinstance(imag, (int, float)) or isinstance(imag, bool):
            raise TypeError("imag must be a number")
        self.real = real
        self.imag = imag
    
    def __str__(self) -> str:
        """
        Return a human-readable string representation of the complex number.

        Returns:
            str: Formatted string in the form 'a+bi', 'a-bi', 'bi', or 'a'.
        """
        if self.imag == 0:
            return f"{self.real}"
        if self.real == 0:
            return f"{self.imag}i"
        if self.imag < 0:
            return f"{self.real}-{-self.imag}i"
        if self.imag > 0:
            return f"{self.real}+{self.imag}i"
        
    def __repr__(self) -> str:
        """
        Return an unambiguoug string representation for debugging.

        Returns:
            str: Representation in the form 'ComplexNumber(real, imag)'.
        """
        return f"ComplexNumber({self.real}, {self.imag})"
    
    def __add__(self, other) -> "ComplexNumber":
        """
        Add this complex number to another ComplexNumber or a real number.

        Args:
            other (ComplexNumber | float): The value to add.

        Raises:
            TypeError: If other is not a ComplexNumber, int, or float.

        Returns:
            ComplexNumber: The resulting sum.
        """
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real + other.real, self.imag + other.imag)
        elif isinstance(other, (int, float)):
            return ComplexNumber(self.real + other, self.imag)
        else:
            raise TypeError("Unsupported type for addition with ComplexNumber.")
        
    def __sub__(self, other) -> "ComplexNumber":
        """
        Subtract another ComplexNumber or a real number from this complex number.

        Args:
            other (ComplexNumber | float): The value to subtract.

        Raises:
            TypeError: If other is not a ComplexNumber, int, or float.

        Returns:
            ComplexNumber: The resulting difference.
        """
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real - other.real, self.imag - other.imag)
        elif isinstance(other, (int, float)):
            return ComplexNumber(self.real - other, self.imag)
        else:
            raise TypeError("Unsupported type for subtraction with ComplexNumber.")

    def __mul__(self, other) -> "ComplexNumber":
        """
        Multiply this complex number by another ComplexNumber or a real number.
        
        Formula for two complex numbers:
            (a + bi) * (c + di) = (ac - bd) + (ad + bc)i

        Args:
            other (ComplexNumber | float): The value to multiply by.

        Raises:
            TypeError: If other is not a ComplexNumber, int, or float.

        Returns:
            ComplexNumber: The resulting product.
        """
        if isinstance(other, ComplexNumber):
            """
            (a + bi) * (c + di) = a * c + a * di + bi * c + bi * di = (ac - bd) + (ad + bc)i
            """
            real_part = self.real * other.real - self.imag * other.imag
            imag_part = self.real * other.imag + self.imag * other.real
            return ComplexNumber(real_part, imag_part)
        elif isinstance(other, (int, float)):
            return ComplexNumber(other * self.real, other * self.imag)
        else:
            raise TypeError("Unsupported type for multiplication with ComplexNumber.")
        
    def __truediv__(self, other) -> "ComplexNumber":
        """
        Divide this complex number by another ComplexNumber or a real number.

        Formula for two complex numbers:
            (a + bi) / (c + di) = ((ac + bd) + (bc - ad)i) / (c^2 + d^2)

        Args:
            other (ComplexNumber | float): The divisor.

        Raises:
            ZeroDivisionError: If dividing by zero or 0 + 0i.
            TypeError: If other is not a ComplexNumber, int, or float.

        Returns:
            ComplexNumber: The resulting quotient.
        """
        if isinstance(other, ComplexNumber):
            """
            (a + bi) / (c + di) = (a + bi) * (c - di) / c * c + d * d = ((ac + bd) + (cb - ad)i) / c * c + d * d 
            => (a + bi) / (c + di) = (ac + bd) / c * c + d * d) + ((cb - ad) / c * c + d * d)i
            """
            denom = other.real ** 2 + other.imag ** 2
            if denom == 0:
                raise ZeroDivisionError("Cannot divide by zero.")
            real_part = ((self.real * other.real) + (self.imag * other.imag)) / denom
            imag_part = ((other.real * self.imag) - (self.real * other.imag)) / denom
            return ComplexNumber(real_part, imag_part)
        elif isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide by zero.")
            else:
                return ComplexNumber(self.real / other, self.imag / other)
        else:
            raise TypeError("Unsupported type for division with ComplexNumber")
        
    def __abs__(self) -> float:
        """
        Calculate the magnitude (modulus) of the complex number: sqrt(a^2 + b^2).

        Returns:
            float: The distance from the origin in the complex plane.
        """
        return (self.real ** 2 + self.imag ** 2) ** (1 / 2)
    
    def __eq__(self, other) -> bool:
        """
        Check equality with another ComplexNumber or a real number.

        Args:
            other (object): The object to compare with.

        Returns:
            bool: True if both values are mathematically equal, False otherwise.
        """
        if isinstance(other, ComplexNumber):
            if self.real == other.real and self.imag == other.imag:
                return True
        elif isinstance(other, (int, float)):
            if self.real == other and self.imag == 0:
                return True
        return False
            
