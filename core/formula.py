"""Algebra: the mathematics behind every neuron in this track, in flashcard order (A1.1 … A2.26)."""

import cmath
import math


# ============= Algebra I =============

# _____________ A1.1 Properties of Real Numbers & Order of Operations _____________

def commutative_addition(a, b):
    """a + b = b + a"""
    return a + b, b + a


def commutative_multiplication(a, b):
    """a × b = b × a"""
    return a * b, b * a


def associative_addition(a, b, c):
    """(a + b) + c = a + (b + c)"""
    return (a + b) + c, a + (b + c)


def associative_multiplication(a, b, c):
    """(a × b) × c = a × (b × c)"""
    return (a * b) * c, a * (b * c)


def distributive(a, b, c):
    """a × (b + c) = a × b + a × c"""
    return a * (b + c), a * b + a * c


def additive_identity(a):
    """a + 0 = a"""
    return a + 0, a


def multiplicative_identity(a):
    """a × 1 = a"""
    return a * 1, a


def additive_inverse(a):
    """a + (−a) = 0"""
    return a + (-a), 0


def multiplicative_inverse(a):
    """a × (1 ÷ a) = 1, for a ≠ 0"""
    return a * (1 / a), 1


def sine_of_solar_altitude(latitude, declination, hour_angle):
    """sin(Hc) = cos(Lat)·cos(δ)·cos(ω) + sin(Lat)·sin(δ), angles in radians"""
    return math.cos(latitude) * math.cos(declination) * math.cos(hour_angle) + math.sin(latitude) * math.sin(declination)


def solar_altitude(sine):
    """Hc = arcsin(sin Hc), in degrees: the sun's angle above the horizon"""
    return math.degrees(math.asin(sine))


# PEMDAS: Parentheses first, then the higher rank goes first; equal ranks go left to right
# (exponents stack right to left). "neg" is a leading minus sign, as in −2² = −(2²).
PRECEDENCE = {"^": 4, "neg": 3, "*": 2, "/": 2, "+": 1, "-": 1}


# _____________ A1.2 Fractions & Rational Arithmetic _____________

# _____________ A1.3 Exponent Rules _____________

def term_multiplication_exponent(a, m, n):
    """aᵐ × aⁿ = aᵐ⁺ⁿ: multiplying powers of the same base adds the exponents."""
    return a ** m * a ** n == a ** (m + n)

def term_division_with_exponent(a, m, n):
    """aᵐ ÷ aⁿ = aᵐ⁻ⁿ, for a ≠ 0: dividing powers of the same base subtracts the exponents."""
    return a ** m / a ** n == a ** (m - n)

def term_with_exponent_raised_by_exponent(a, m, n):
    """(aⁿ)ᵐ = aᵐⁿ: a power raised to a power multiplies the exponents."""
    return (a ** n) ** m == a ** (m * n)

def term_with_exponent_equal_to_zero(a):
    """a⁰ = 1, for a ≠ 0 (0⁰ is undefined, though Python returns 1)."""
    return a ** 0 == 1

def term_with_negative_exponent(a, m):
    """a⁻ᵐ = 1 ÷ aᵐ, for a ≠ 0: a negative exponent is the reciprocal of the positive power."""
    return a ** (-m) == 1 / a ** m

# _____________ A1.4 Radicals & Rational Exponents _____________

def term_with_exponent_divided_by_exponent(a, m, n):
    """aᵐᐟⁿ = ⁿ√(aᵐ) = (ⁿ√a)ᵐ, for a ≥ 0, n ≠ 0: the denominator is the root, the numerator the power."""
    return math.isclose(a ** (m / n), (a ** m) ** (1 / n)) and math.isclose(a ** (m / n), (a ** (1 / n)) ** m)

def root_term_multiplication(a, b):
    """√(ab) = √a × √b, for a, b ≥ 0: the root of a product is the product of the roots."""
    return math.isclose(math.sqrt(a * b), math.sqrt(a) * math.sqrt(b))

# _____________ A1.5 Scientific Notation & Significant Figures _____________

# _____________ A1.6 Slope _____________

def rise(y1, y2):
    """Δy = y₂ − y₁"""
    return y2 - y1


def run(x1, x2):
    """Δx = x₂ − x₁"""
    return x2 - x1


def slope(x1, y1, x2, y2):
    """m = (y₂ − y₁) / (x₂ − x₁)"""
    return rise(y1, y2) / run(x1, x2)


def y_intercept(m, x1, y1):
    """b = y₁ − m·x₁: where the line crosses x = 0."""
    return y1 - m * x1


def x_intercept(m, x1, y1):
    """x = x₁ − y₁ / m: where the line crosses y = 0."""
    return x1 - y1 / m


def angle_of_inclination(m):
    """θ = arctan(m), in degrees from the positive x-axis."""
    return math.degrees(math.atan(m))


def slope_intercept_form(m, b, x):
    """y = mx + b"""
    return m * x + b


def point_slope_form(m, x1, y1, x):
    """y − y₁ = m(x − x₁), solved for y"""
    return y1 + m * (x - x1)


def standard_form(x1, y1, x2, y2):
    """Ax + By = C with A = y₂ − y₁, B = x₁ − x₂, C = A·x₁ + B·y₁"""
    A, B = y2 - y1, x1 - x2
    return A, B, A * x1 + B * y1


# _____________ A1.7 Equations of a Line _____________

def linear_form(b, x, m=None, y2=None, y1=None, x2=None, x1=None):
    """y = mx + b: slope-intercept form, y for a given x.

    m is the slope (the change in y per 1 unit of x), b the y-intercept (y where
    x = 0) and x the input. Without m, the slope comes from two points (x₁, y₁)
    and (x₂, y₂) on the line: m = (y₂ − y₁) / (x₂ − x₁), for x₁ ≠ x₂.
    """
    if m is None:
        m = rise(y2, y1) / run(x2, x1)
    return m * x + b


def point_form_slope(x1, y1, m, x):
    """y − y₁ = m(x − x₁), solved for y"""
    return m * (x - x1) + y1


def standard_form_for_linear_form(A, B, C, x):
    """Ax + By = C, solved for y: y = (C − Ax) / B, for B ≠ 0"""
    return (C - A * x) / B


def x_intercept_of_linear_form(m, b):
    """x = −b / m: where y = 0, for m ≠ 0"""
    return -b / m


def standard_coefficients(m, b):
    """y = mx + b rearranged to Ax + By = C: A = −m, B = 1, C = b"""
    return -m, 1, b


# _____________ A1.8 Parallel & Perpendicular Lines _____________

def is_parallel(m1=None, m2=None, x1=None, y1=None, x2=None, y2=None, x3=None, y3=None, x4=None, y4=None):
    """m₁ = m₂: two lines are parallel when their slopes are equal (they never meet).

    m₁ is the slope of line 1 and m₂ the slope of line 2. Instead of a slope, pass two points
    on that line and the slope is found with slope(): line 1 through (x₁, y₁) and (x₂, y₂),
    line 2 through (x₃, y₃) and (x₄, y₄). A vertical line (x₁ = x₂) has no defined slope; it
    is taken as m = ∞, so two vertical lines are parallel. Slopes are compared with a small
    tolerance, since decimals computed from points are rounded.
    """
    if m1 is None:
        m1 = math.inf if run(x1, x2) == 0 else slope(x1, y1, x2, y2)
    if m2 is None:
        m2 = math.inf if run(x3, x4) == 0 else slope(x3, y3, x4, y4)
    if math.isinf(m1) or math.isinf(m2):
        return math.isinf(m1) and math.isinf(m2)
    return math.isclose(m1, m2, abs_tol=1e-12)

def is_perpendicular(m1=None, m2=None, x1=None, y1=None, x2=None, y2=None, x3=None, y3=None, x4=None, y4=None):
    """m₁ · m₂ = −1: two lines are perpendicular (meet at a right angle) when their slopes multiply to −1.

    m₁ and m₂ are the slopes of lines 1 and 2, or pass two points per line as in is_parallel():
    line 1 through (x₁, y₁) and (x₂, y₂), line 2 through (x₃, y₃) and (x₄, y₄). The product
    rule cannot cover a vertical line (m = ∞, undefined): a vertical line is perpendicular to
    a horizontal one (m = 0), the exception on the card.
    """
    if m1 is None:
        m1 = math.inf if run(x1, x2) == 0 else slope(x1, y1, x2, y2)
    if m2 is None:
        m2 = math.inf if run(x3, x4) == 0 else slope(x3, y3, x4, y4)
    if math.isinf(m1) or math.isinf(m2):
        return (math.isinf(m1) and m2 == 0) or (math.isinf(m2) and m1 == 0)
    return math.isclose(m1 * m2, -1)

# _____________ A1.9 Functions, Domain & Range _____________

def function_notation(f, x):
    """y = f(x): substitute the input x into the rule f to get its one output."""
    return f(x)


def denominator_allowed(g):
    """1 / g(x) needs g(x) ≠ 0: no division by zero."""
    return g != 0


def even_root_allowed(g):
    """√g(x) needs g(x) ≥ 0: no even root of a negative."""
    return g >= 0


def log_allowed(g):
    """ln g(x) needs g(x) > 0: no logarithm of zero or a negative."""
    return g > 0


def vertical_line_test(pairs):
    """A relation is a function when each x maps to exactly one y: no vertical line meets its graph twice."""
    outputs = {}
    for x, y in pairs:
        if outputs.setdefault(x, y) != y:
            return False
    return True


# _____________ A1.10 Solving Linear & Literal Equations _____________

def balance_add(a, b, c):
    """a = b ⇒ a + c = b + c: adding the same c to both sides keeps the equation true."""
    return a + c, b + c


def balance_multiply(a, b, c):
    """a = b ⇒ ac = bc: multiplying both sides by the same c keeps the equation true (undo it only if c ≠ 0)."""
    return a * c, b * c


def linear_solution(a, b, c):
    """ax + b = c ⇒ x = (c − b) / a: undo the + b first, then the × a."""
    return (c - b) / a


def literal_height(A, b):
    """A = ½bh ⇒ h = 2A / b: the triangle-area formula solved for its height."""
    return 2 * A / b


# _____________ A1.11 Absolute Value Equations & Inequalities _____________

def absolute_value(x):
    """|x| = x when x ≥ 0, −x when x < 0: the distance from x to 0."""
    return x if x >= 0 else -x


def abs_equation(a, r):
    """|x − a| = r ⇔ x = a ± r: the two points at distance r from a (none when r < 0)."""
    return a - r, a + r


def abs_less_than(x, a, r):
    """|x − a| < r ⇔ a − r < x < a + r: within r of a, one interval (and)."""
    return a - r < x < a + r


def abs_greater_than(x, a, r):
    """|x − a| > r ⇔ x < a − r or x > a + r: farther than r from a, two rays (or)."""
    return x < a - r or x > a + r


def triangle_inequality(a, b):
    """|a + b| ≤ |a| + |b|: the size of a sum never exceeds the sum of the sizes."""
    return absolute_value(a + b) <= absolute_value(a) + absolute_value(b)


# _____________ A1.12 Systems of Linear Equations _____________

# _____________ A1.13 Polynomial Products & Special Products _____________

def polynomial_products(a, b):
    """(a ± b)² = a² ± 2ab + b²: squaring a binomial gives the square of each term plus twice their product.

    abs_tol: when a ≈ b, both sides of (a − b)² are near 0 and a relative tolerance alone can't match them.
    """
    return math.isclose((a + b) ** 2, a ** 2 + 2 * a * b + b ** 2, abs_tol=1e-9) and math.isclose((a - b) ** 2, a ** 2 - 2 * a * b + b ** 2, abs_tol=1e-9)

def special_products(a, b):
    """(a + b)(a − b) = a² − b²: the difference of squares, where the middle terms +ab and −ab cancel."""
    return math.isclose((a + b) * (a - b), a ** 2 - b ** 2, abs_tol=1e-9)
    

# _____________ A1.14 Factoring _____________

def factored_form(a, r1, r2, x):
    """y = a(x − r₁)(x − r₂)"""
    return a * (x - r1) * (x - r2)


def convert_standard_form_to_factored_form(a, b, c):
    """ax² + bx + c = a(x − r₁)(x − r₂), with r = (−b ± √Δ) / 2a (real only when Δ ≥ 0)."""
    d = discriminant(a, b, c)
    if d < 0:
        raise ValueError("The quadratic does not have real roots.")
    root1 = (-b + math.sqrt(d)) / (2 * a)
    root2 = (-b - math.sqrt(d)) / (2 * a)
    return a, root1, root2


def convert_vertex_form_to_factored_form(a, h, k):
    """a(x − h)² + k = 0 gives (x − h)² = −k/a, so r = h ± √(−k/a) (real only when −k/a ≥ 0)."""
    square = -k / a
    if square < 0:
        raise ValueError("The vertex form does not yield real roots.")
    root1 = h + math.sqrt(square)
    root2 = h - math.sqrt(square)
    return a, root1, root2


def convert_factored_form_to_standard_form(a, r1, r2):
    """a(x − r₁)(x − r₂) = ax² − a(r₁ + r₂)x + a·r₁r₂"""
    b = -a * (r1 + r2)
    c = a * r1 * r2
    return a, b, c


def ac_method(a, b, c):
    """The two numbers m, n with m·n = ac and m + n = b, which split bx into mx + nx.

    They are the roots of t² − bt + ac = 0, so m, n = (b ± √Δ) / 2: whole numbers
    exactly when a, b, c are whole and Δ is a perfect square.
    """
    d = discriminant(a, b, c)
    return (b + math.sqrt(d)) / 2, (b - math.sqrt(d)) / 2


# _____________ A1.15 Quadratic Formula & Discriminant _____________

def parabola(a, b, c, x):
    """y = ax² + bx + c"""
    return a * x**2 + b * x + c


def discriminant(a, b, c):
    """Δ = b² − 4ac"""
    return b**2 - 4 * a * c


def quadratic_formula(a, b, c):
    """x = (−b ± √(b² − 4ac)) / 2a: both solutions of ax² + bx + c = 0."""
    root = cmath.sqrt(discriminant(a, b, c))
    return (-b + root) / (2 * a), (-b - root) / (2 * a)


def x_intercepts(a, b, c):
    """Where y = 0: the real solutions of the quadratic formula (none when Δ < 0)."""
    if discriminant(a, b, c) < 0:
        return []
    return sorted({x.real for x in quadratic_formula(a, b, c)})


def axis_of_symmetry(a, b):
    """x = −b / 2a"""
    return -b / (2 * a)


def vertex(a, b, c):
    """(h, k) with h = −b / 2a and k = f(h)"""
    h = axis_of_symmetry(a, b)
    return h, parabola(a, b, c, h)


def y_intercept_of_parabola(a, b, c):
    """(0, f(0)) = (0, c)"""
    return 0, parabola(a, b, c, 0)


def opens(a):
    """Up when a > 0 (the vertex is a minimum), down when a < 0 (a maximum)."""
    return "up" if a > 0 else "down"


# _____________ A1.16 Vertex Form & Completing the Square _____________

def vertex_form(a, h, k, x):
    """y = a(x − h)² + k"""
    return a * (x - h) ** 2 + k


def convert_standard_form_to_vertex_form(a, b, c):
    """Complete the square: ax² + bx + c = a(x − h)² + k, with h = −b / 2a and k = f(h)."""
    h = -b / (2 * a)
    k = parabola(a, b, c, h)
    return a, h, k


def convert_vertex_form_to_standard_form(a, h, k):
    """a(x − h)² + k = ax² − 2ahx + (ah² + k)"""
    b = -2 * a * h
    c = a * h**2 + k
    return a, b, c


def convert_factored_form_to_vertex_form(a, r1, r2):
    """The vertex sits midway between the roots: h = (r₁ + r₂) / 2, k = a(h − r₁)(h − r₂)."""
    h = (r1 + r2) / 2
    k = factored_form(a, r1, r2, h)
    return a, h, k


# _____________ A1.17 Quadratic & Polynomial Inequalities _____________

# _____________ A1.18 Direct & Inverse Variation _____________

def direct_variation(k, x):
    """y = kx: y varies directly with x.

    k is the constant of variation (k ≠ 0): the ratio y / x = k is the same for
    every point, so multiplying x by c multiplies y by c, and the graph is a
    line through the origin with slope k.
    """
    return k * x

def indirect_variation(k, x):
    """y = k / x, for x ≠ 0: y varies inversely (indirectly) with x.

    k is the constant of variation (k ≠ 0): the product xy = k is the same for
    every point, so multiplying x by c divides y by c, and the graph is a
    hyperbola with asymptotes x = 0 and y = 0 (it never touches either axis).
    """
    return k / x

# _____________ A1.19 Ratios, Proportions & Percent Change _____________

def ratio(a, b):
    """a : b"""
    return a, b

def proportion(a, b, c, d):
    """a : b = c : d: two ratios are in proportion when a ÷ b = c ÷ d (b, d ≠ 0)."""
    return a / b == c / d

def percent_change(original, new):
    """(new − original) ÷ original × 100%, for original ≠ 0: positive is an increase, negative a decrease."""
    return (new - original) / original * 100

# _____________ A1.20 Linear Inequalities _____________

def linear_inequality(a, b, c):
    """a > b implies a + c > b + c and ac > bc for c > 0, ac < bc for c < 0 (c ≠ 0)."""
    return (a > b) == (a + c > b + c) and (a > b) == (a*c > b*c if c > 0 else a*c < b*c)

# _____________ A1.21 Sets, Set Operations & Interval Notation _____________

# ============= Algebra II =============

# _____________ A2.1 Functions: Composition & Inverses _____________

# _____________ A2.2 Parent Functions & Function Families _____________

# _____________ A2.3 Even & Odd Functions _____________

# _____________ A2.4 Piecewise & Step Functions _____________

# _____________ A2.5 Transformations of Functions _____________

# _____________ A2.6 Complex Numbers _____________

def complex_to_real(i):
    """i² = −1"""
    return i**2

def complex_standard_form(a, b):
    """z = a + bi"""
    return complex(a, b)

def complex_conjugate(z):
    """If z = a + bi, then z̄ = a − bi"""
    return z.real - z.imag * 1j

def complex_modulus(z):
    """|z| = √(a² + b²)"""
    return abs(z)


# _____________ A2.7 Polynomial Long & Synthetic Division _____________

# _____________ A2.8 Remainder, Factor & Rational Root Theorems _____________

# _____________ A2.9 Polynomial Graphs: End Behavior & Multiplicity _____________

# _____________ A2.10 Rational Functions & Asymptotes _____________

# _____________ A2.11 Rational Equations & Inequalities _____________

# _____________ A2.12 Radical Equations & Extraneous Roots _____________

# _____________ A2.13 Exponential Growth & Decay _____________

# _____________ A2.14 Logarithms: Definition & Properties _____________

# _____________ A2.15 Graphs of Exponential & Logarithmic Functions _____________

# _____________ A2.16 Change of Base & Exponential Equations _____________

# _____________ A2.17 Logarithmic Equations _____________

# _____________ A2.18 Arithmetic Sequences & Series _____________

# _____________ A2.19 Geometric Sequences & Series _____________

# _____________ A2.20 Arithmetic, Geometric & Harmonic Means _____________

# _____________ A2.21 Sigma Notation & Summation Formulas _____________

# _____________ A2.22 Mathematical Induction _____________

def base_case(P, n0):
    """P(n₀) is true: check the first value directly."""
    return P(n0)


def inductive_step(P, k):
    """P(k) ⇒ P(k + 1): an implication, false only when P(k) holds and P(k + 1) does not."""
    return not P(k) or P(k + 1)


def strong_inductive_step(P, n0, k):
    """P(n₀), …, P(k) ⇒ P(k + 1): the step may assume every earlier case."""
    return not all(P(j) for j in range(n0, k + 1)) or P(k + 1)


def induction(P, n0, n):
    """P(n₀) and P(k) ⇒ P(k + 1) for n₀ ≤ k < n: the dominoes fall from n₀ through n (a finite check, not the proof)."""
    return base_case(P, n0) and all(inductive_step(P, k) for k in range(n0, n))


def sum_of_first_n(n):
    """1 + 2 + ⋯ + n = n(n + 1) / 2: the card's example, proved by induction."""
    return n * (n + 1) / 2


# _____________ A2.23 Binomial Theorem _____________

# _____________ A2.24 Matrix Operations _____________

# _____________ A2.25 Determinants, Inverses & Cramer’s Rule _____________

# _____________ A2.26 Conic Sections _____________
