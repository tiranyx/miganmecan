"""Distribution-free bounds on a percentile from a measured sample (order statistics).

Use when characterising a material or part by measuring n pieces (size, mass, hardness) and the
distribution is unknown. Sort the measurements x(1) <= ... <= x(n). The number of pieces below the
true p-percentile is Binomial(n, p), so:

- one-sided: P(x(u) >= true p-percentile) = P(B <= u - 1)
- two-sided: P(x(l) <= true p-percentile <= x(u)) = P(l <= B <= u - 1)

The minimum n for which the largest measurement bounds the p-percentile with confidence c is the
success-run size n >= ln(1 - c) / ln(p) (e.g. 29 pieces for the 90th percentile at 95 %);
MiganPy `minimum_n(target=p, alpha=1-c)` computes the same number.
"""
from __future__ import annotations

import math


def _cek(n: int, p: float, kepercayaan: float) -> None:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n harus bilangan bulat >= 1")
    if not 0 < p < 1:
        raise ValueError("persentil p harus 0 < p < 1 (mis. 0,9 untuk P90)")
    if not 0 < kepercayaan < 1:
        raise ValueError("kepercayaan harus 0 < c < 1")


def binom_cdf(k: int, n: int, p: float) -> float:
    """P(B <= k) for B ~ Binomial(n, p), summed in log space so large n does not underflow."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    lp, lq = math.log(p), math.log1p(-p)
    total = 0.0
    for i in range(k + 1):
        total += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
    return min(total, 1.0)


def n_min_batas_atas(p: float, kepercayaan: float = 0.95) -> int:
    """Smallest n for which the largest of n measurements bounds the p-percentile with the given confidence."""
    _cek(1, p, kepercayaan)
    n = max(1, math.ceil(math.log1p(-kepercayaan) / math.log(p)))
    # One-step guards for floating-point rounding exactly at the integer boundary.
    if n > 1 and 1 - p ** (n - 1) >= kepercayaan:
        n -= 1
    elif 1 - p ** n < kepercayaan:
        n += 1
    return n


def rank_batas_atas(n: int, p: float, kepercayaan: float = 0.95) -> int | None:
    """1-based rank u such that x(u) is an upper bound of the p-percentile with at least the given
    confidence; the smallest such rank. None if n is too small (see n_min_batas_atas)."""
    _cek(n, p, kepercayaan)
    for u in range(1, n + 1):
        if binom_cdf(u - 1, n, p) >= kepercayaan:
            return u
    return None


def rank_selang(n: int, p: float, kepercayaan: float = 0.95) -> tuple[int, int] | None:
    """1-based ranks (l, u) with P(x(l) <= p-percentile <= x(u)) >= kepercayaan, equal tails (each <= α/2).
    None if n is too small for such an interval."""
    _cek(n, p, kepercayaan)
    alfa2 = (1 - kepercayaan) / 2
    if binom_cdf(0, n, p) > alfa2:   # even x(1) misses the percentile from above more often than α/2
        return None
    l = 1
    while l + 1 <= n and binom_cdf(l, n, p) <= alfa2:   # cdf(l) = P(B <= (l+1) - 1)
        l += 1
    u = next((u for u in range(1, n + 1) if binom_cdf(u - 1, n, p) >= 1 - alfa2), None)
    if u is None or u <= l or binom_cdf(u - 1, n, p) - binom_cdf(l - 1, n, p) < kepercayaan:
        return None
    return l, u
