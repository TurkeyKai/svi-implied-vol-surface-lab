"""Zero-dependency Gatheral Raw SVI Volatility Surface Calibration & Arbitrage Checks."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass(frozen=True)
class SVIParams:
    """Gatheral Raw SVI parameterization: w(k) = a + b*(rho*(k-m) + sqrt((k-m)^2 + sigma^2))."""

    a: float
    b: float
    rho: float
    m: float
    sigma: float


@dataclass(frozen=True)
class SVICalibration:
    maturity: float
    params: SVIParams
    log_moneyness: List[float]
    market_iv: List[float]
    fitted_iv: List[float]
    rmse_iv: float
    butterfly_free: bool
    min_durrleman_g: float


def svi_total_variance(k: float, p: SVIParams) -> float:
    """Total implied variance w(k) = sigma_imp(k)^2 * T under Raw SVI."""
    dx = k - p.m
    return p.a + p.b * (p.rho * dx + math.sqrt(dx * dx + p.sigma * p.sigma))


def svi_implied_vol(k: float, maturity: float, p: SVIParams) -> float:
    if maturity <= 0.0:
        raise ValueError("maturity must be positive")
    w = svi_total_variance(k, p)
    if w <= 0.0:
        raise ValueError(f"Non-positive total variance w({k:.3f})={w:.6f}")
    return math.sqrt(w / maturity)


def durrleman_g(k: float, p: SVIParams) -> float:
    """Durrleman (2005) / Gatheral-Jacquier (2014) butterfly-arbitrage density indicator g(k) >= 0."""
    dx = k - p.m
    r = math.sqrt(dx * dx + p.sigma * p.sigma)
    w = p.a + p.b * (p.rho * dx + r)
    if w <= 1e-12:
        return -1.0
    wp = p.b * (p.rho + dx / r)
    wpp = p.b * (p.sigma * p.sigma) / (r * r * r)
    term1 = (1.0 - (k * wp) / (2.0 * w)) ** 2
    term2 = (wp * wp / 4.0) * (1.0 / w + 0.25)
    return term1 - term2 + 0.5 * wpp


def check_butterfly_arbitrage(p: SVIParams, k_min: float = -0.6, k_max: float = 0.6, n_grid: int = 121) -> Tuple[bool, float]:
    """Verify g(k) >= 0 across a log-moneyness grid (no static butterfly arbitrage)."""
    min_g = float("inf")
    for i in range(n_grid):
        k = k_min + (k_max - k_min) * (i / (n_grid - 1))
        g = durrleman_g(k, p)
        if g < min_g:
            min_g = g
    return min_g >= -1e-6, min_g


def check_calendar_arbitrage(
    short_slice: SVIParams,
    long_slice: SVIParams,
    k_min: float = -0.5,
    k_max: float = 0.5,
    n_grid: int = 81,
) -> Tuple[bool, float]:
    """Verify total variance w_long(k) >= w_short(k) across strikes (no calendar arbitrage)."""
    min_gap = float("inf")
    for i in range(n_grid):
        k = k_min + (k_max - k_min) * (i / (n_grid - 1))
        gap = svi_total_variance(k, long_slice) - svi_total_variance(k, short_slice)
        if gap < min_gap:
            min_gap = gap
    return min_gap >= -1e-6, min_gap


def _nelder_mead(fn, x0: List[float], steps: List[float], max_iter: int = 600, tol: float = 1e-10) -> List[float]:
    n = len(x0)
    simplex = [x0[:]]
    for i in range(n):
        pt = x0[:]
        pt[i] += steps[i]
        simplex.append(pt)
    vals = [fn(pt) for pt in simplex]

    for _ in range(max_iter):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        simplex = [simplex[i] for i in order]
        vals = [vals[i] for i in order]
        if vals[-1] - vals[0] < tol:
            break
        centroid = [sum(simplex[i][j] for i in range(n)) / n for j in range(n)]
        xr = [centroid[j] + (centroid[j] - simplex[-1][j]) for j in range(n)]
        vr = fn(xr)
        if vals[0] <= vr < vals[-2]:
            simplex[-1], vals[-1] = xr, vr
        elif vr < vals[0]:
            xe = [centroid[j] + 2.0 * (xr[j] - centroid[j]) for j in range(n)]
            ve = fn(xe)
            if ve < vr:
                simplex[-1], vals[-1] = xe, ve
            else:
                simplex[-1], vals[-1] = xr, vr
        else:
            xc = [centroid[j] + 0.5 * (simplex[-1][j] - centroid[j]) for j in range(n)]
            vc = fn(xc)
            if vc < vals[-1]:
                simplex[-1], vals[-1] = xc, vc
            else:
                for i in range(1, n + 1):
                    simplex[i] = [simplex[0][j] + 0.5 * (simplex[i][j] - simplex[0][j]) for j in range(n)]
                    vals[i] = fn(simplex[i])
    return simplex[0]


def calibrate_svi_slice(
    maturity: float,
    log_moneyness: Sequence[float],
    market_iv: Sequence[float],
) -> SVICalibration:
    """Calibrate Gatheral Raw SVI parameters to a single expiry smile via Nelder-Mead."""
    if maturity <= 0.0:
        raise ValueError("maturity must be positive")
    if len(log_moneyness) != len(market_iv) or len(log_moneyness) < 5:
        raise ValueError("Need at least 5 matched (log_moneyness, market_iv) points")

    target_w = [iv * iv * maturity for iv in market_iv]
    min_w = min(target_w)

    def _loss(vec: List[float]) -> float:
        a, b, rho, m, sigma = vec
        if b <= 1e-4 or sigma <= 1e-3 or not (-0.98 < rho < 0.98):
            return 1e9
        if a + b * sigma * math.sqrt(max(1e-8, 1.0 - rho * rho)) <= 1e-6:
            return 1e9
        p = SVIParams(a=a, b=b, rho=rho, m=m, sigma=sigma)
        mse = 0.0
        for k, tw in zip(log_moneyness, target_w):
            w_hat = svi_total_variance(k, p)
            if w_hat <= 0.0:
                return 1e9
            err = w_hat - tw
            mse += err * err
        return mse / len(target_w)

    x0 = [min_w * 0.7, 0.08, -0.5, 0.0, 0.15]
    steps = [max(0.005, min_w * 0.2), 0.04, 0.2, 0.05, 0.05]
    best = _nelder_mead(_loss, x0, steps)
    params = SVIParams(a=best[0], b=best[1], rho=best[2], m=best[3], sigma=best[4])
    fitted = [svi_implied_vol(k, maturity, params) for k in log_moneyness]
    rmse = math.sqrt(sum((f - m_iv) ** 2 for f, m_iv in zip(fitted, market_iv)) / len(market_iv))
    bf_ok, min_g = check_butterfly_arbitrage(params)
    return SVICalibration(
        maturity=maturity,
        params=params,
        log_moneyness=list(log_moneyness),
        market_iv=list(market_iv),
        fitted_iv=fitted,
        rmse_iv=rmse,
        butterfly_free=bf_ok,
        min_durrleman_g=min_g,
    )


def demo_equity_smile() -> Tuple[float, List[float], List[float]]:
    """Synthetic equity index 6-month volatility skew with realistic negative rho."""
    t = 0.5
    true_p = SVIParams(a=0.014, b=0.075, rho=-0.62, m=0.02, sigma=0.14)
    ks = [-0.30, -0.22, -0.15, -0.08, -0.03, 0.0, 0.04, 0.10, 0.18, 0.26]
    ivs = [svi_implied_vol(k, t, true_p) for k in ks]
    return t, ks, ivs
