from dataclasses import dataclass

def gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)

# use this class to make fractions immutable for use as dictionary keys
@dataclass(frozen=True)
class FrozenFraction:
    numerator: int
    denominator: int

    # used for sorting
    def __lt__(self, other):
        return self.numerator * other.denominator < other.numerator * self.denominator

class Fraction:
    """
    A class representing a fraction, with a numerator and denominator.
    Fractions are automatically reduced to lowest terms, and the denominator is made to be positive.
    """
    numerator: int
    denominator: int

    def __init__(self, a: int, b: int):
        if b == 0:
            raise ValueError("Denominator must be nonzero.")
        if b < 0:
            a, b = -a, -b
        common = gcd(a, b)
        self.numerator = a // common
        self.denominator = b // common

    # basic operations
    
    def __add__(self, other):
        new_a = self.numerator * other.denominator + other.numerator * self.denominator
        new_b = self.denominator * other.denominator
        return Fraction(new_a, new_b)

    def __sub__(self, other):
        new_a = self.numerator * other.denominator - other.numerator * self.denominator
        new_b = self.denominator * other.denominator
        return Fraction(new_a, new_b)
    
    def __mul__(self, other):
        new_a = self.numerator * other.numerator
        new_b = self.denominator * other.denominator
        return Fraction(new_a, new_b)
    
    def __truediv__(self, other):
        if other.numerator == 0:
            raise ValueError("Cannot divide by zero.")
        new_a = self.numerator * other.denominator
        new_b = self.denominator * other.numerator
        return Fraction(new_a, new_b)
    
    def __lt__(self, other):
        return self.numerator * other.denominator < other.numerator * self.denominator

    def __eq__(self, other):
        if not isinstance(other, Fraction):
            raise ValueError("Tried to compare Fraction with non-Fraction.")
        return self.numerator == other.numerator and self.denominator == other.denominator

    def __hash__(self):
        return hash((self.numerator, self.denominator))

    def __str__(self):
        return f"{self.numerator}/{self.denominator}"