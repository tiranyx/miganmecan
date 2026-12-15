"""Small-sample reporting: never report a pass rate without n and an interval."""
import math


def wilson(lulus: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion (95 % by default)."""
    if n <= 0:
        raise ValueError("n harus > 0")
    if not 0 <= lulus <= n:
        raise ValueError("lulus harus 0..n")
    p = lulus / n
    den = 1 + z * z / n
    tengah = (p + z * z / (2 * n)) / den
    lebar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, tengah - lebar), min(1.0, tengah + lebar)
