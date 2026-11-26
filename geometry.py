"""
documentation
"""

import math

class Vector3:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    # ------ basic vector arithmetic
    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar):
        return Vector3(scalar * self.x, scalar * self.y, scalar * self.z)

    def __truediv__(self, scalar):
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)

    def __neg__(self):
        return Vector3(self.x * -1, self.y * -1,  self.z * -1)

    # ------ representation, comparison
    def __repr__(self):
        return f"Vector3({self.x}, {self.y}, {self.z})"

    def __eq__(self, other):
        if not isinstance(other, Vector3): return NotImplemented 
        return self.x == other.x and self.y == other.y and self.z == other.z

    def to_tuple(self):
        return (self.x, self.y, self.z)

    # ------ vector measurements
    def magnitude(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)

    def normalize(self):
        mag = self.magnitude()
        if mag == 0: raise ValueError

        return Vector3(self.x / mag, self.y / mag, self.z / mag)

    def distance_to(self, other):
        return (self - other).magnitude()

    # ------ vector relationships
    def dot(self, other):
        return (self.x * other.x) + (self.y * other.y) + (self.z * other.z)

    def cross(self, other):
        return Vector3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

    def angle_between(self, other):
        denominator = self.magnitude() * other.magnitude()

        if denominator == 0: raise ValueError

        cosine = self.dot(other) / denominator
        cosine = max(-1.0, min(1.0, cosine))

        return math.acos(cosine)

    # ------ interpolation
    def linterp(self, other, t):
        return self + (other - self) * t

 # ------ geo transforms (change one coord only)
def rotate_x(point, angle):
    cos_a, sin_a = math.cos(angle), math.sin(angle)

    return Vector3(
        point.x,
        point.y * cos_a - point.z * sin_a,
        point.y * sin_a + point.z * cos_a
    )

def rotate_y(point, angle):
    cos_a, sin_a = math.cos(angle), math.sin(angle)

    return Vector3(
        point.x * cos_a - point.z * sin_a,
        point.y,
        point.x * sin_a + point.z * cos_a
    )

def rotate_z(point, angle):
    cos_a, sin_a = math.cos(angle), math.sin(angle)

    return Vector3(
        point.x * cos_a - point.y * sin_a,
        point.x * sin_a + point.y * cos_a,
        point.z
    )
    
def rotate_around_pivot(point, pivot, angle):
    rotated = rotate_y(point - pivot, angle)
    return rotated + pivot

def translate(point, offset):
    return point + offset

# ------ coord system utilities
def create_basis(axis): # creates an arbitrary 3D coord system around a vector
    n = axis.normalize()
    if abs(n.y) < 0.9:
        helper = Vector3(0, 1, 0)
    else:
        helper = Vector3(1, 0, 0)

    u = helper.cross(n).normalize()
    v = n.cross(u).normalize()

    return u, v

def local_to_world(point, origin, u, v, n):
    return origin + u * point.x + v * point.y + n * point.z