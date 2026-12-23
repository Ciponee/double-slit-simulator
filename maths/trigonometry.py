#Custom math functions built from scratch

PI = 3.14159265358979323846

def _validate_inputs(x: float, epsilon: float) -> None:
    """
    Validate that x and epsilon are valid numbers and epsilon is positive.

    Args:
        x (float): The angle is radians.
        epsilon (float): The error margin threshold.

    Raises:
        TypeError: If x or epsilon is not an int or float (or is a bool).
        ValueError: If epsilon is less than or equal to zero.
    """
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        raise TypeError("x must be a number")
    if not isinstance(epsilon, (int, float)) or isinstance(epsilon, bool):
            raise TypeError("epsilon must be a number")
    if epsilon <= 0:
        raise ValueError("epsilon must be positive")
    
def _normalize_angle(x: float) -> float:
    """
    Reduce an angle in radians to the range [-PI, PI] for Taylor accuracy.

    Args:
        x (float): The angle in radians.

    Returns:
        float: The equivalent angle in the range [-PI, PI].
    """
    TWO_PI = 2.0 * PI
    x = x % TWO_PI
    if x > PI:
        x -= TWO_PI
    return x

def sinus(x: float, epsilon: float = 1e-7) -> float:
    """
    Compute an approximation of sin(x) with error margin epsilon.

    Args:
        x (float): The angle in radians.
        epsilon (float, optional): The error margin. Defaults to 1e-7.

    Raises:
        TypeError: If x or epsilon is not a number.
        ValueError: If epsilon <= 0.
    
    Returns:
        float: The approximation of sin(x).
    """
    _validate_inputs(x, epsilon)
    x = _normalize_angle(x)
    
    total = 0.0
    term = float(x)
    contor = 3
    
    while abs(term) > epsilon:
        total += term
        term *= (-1) * (x * x) / ((contor - 1) * contor)
        contor += 2
        
    return total

def cosinus(x: float, epsilon: float = 1e-7) -> float:
    """
    Compute an approximation of cos(x) with error margin epsilon.

    Args:
        x (float): The angle in radians.
        epsilon (float, optional): The error margin. Defaults to 1e-7.

    Raises:
        TypeError: If x or epsilon is not a number.
        ValueError: If epsilon <= 0.

    Returns:
        float: The approximation of cos(x).
    """
    _validate_inputs(x, epsilon)
    x = _normalize_angle(x)
    
    total = 0.0
    term = 1.0
    contor = 2
    
    while abs(term) > epsilon:
        total += term
        term *= (-1) * (x * x) / ((contor - 1) * contor)
        contor += 2
        
    return total