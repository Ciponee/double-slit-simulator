class ComplexNumber:
    def __init__(self, real = 0.0, imag = 0.0):
        if not isinstance(real, (int, float)) or isinstance(real, bool):
            raise TypeError("real must be a number")
        if not isinstance(imag, (int, float)) or isinstance(imag, bool):
            raise TypeError("imag must be a number")
        self.real = real
        self.imag = imag
    
    def __str__(self):
        if self.imag == 0:
            return f"{self.real}"
        if self.real == 0:
            return f"{self.imag}i"
        if self.imag < 0:
            return f"{self.real}-{-self.imag}i"
        if self.imag > 0:
            return f"{self.real}+{self.imag}i"
        
    def __repr__(self):
        return f"ComplexNumber({self.real}, {self.imag})"
    
    def __add__(self, other):
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real + other.real, self.imag + other.imag)
        elif isinstance(other, (int, float)):
            return ComplexNumber(self.real + other, self.imag)
        else:
            raise TypeError("Unsupported type for addition with ComplexNumber.")
        
    def __sub__(self, other):
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real - other.real, self.imag - other.imag)
        elif isinstance(other, (int, float)):
            return ComplexNumber(self.real - other, self.imag)
        else:
            raise TypeError("Unsupported type for subtraction with ComplexNumber.")

    def __mul__(self, other):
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
        
    def __truediv__(self, other):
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
        
    def __abs__(self):
        return (self.real ** 2 + self.imag ** 2) ** (1 / 2)
    
    def __eq__(self, other):
        if isinstance(other, ComplexNumber):
            if self.real == other.real and self.imag == other.imag:
                return True
        elif isinstance(other, (int, float)):
            if self.real == other and self.imag == 0:
                return True
        return False
            
