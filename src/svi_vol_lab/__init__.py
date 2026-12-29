"""Gatheral Raw SVI Implied Volatility Surface Calibration & Arbitrage Diagnostics."""

from .engine import (
    SVICalibration,
    SVIParams,
    calibrate_svi_slice,
    check_butterfly_arbitrage,
    check_calendar_arbitrage,
    demo_equity_smile,
    durrleman_g,
    svi_implied_vol,
    svi_total_variance,
)
from .report import generate_html_report

__all__ = [
    "SVIParams",
    "SVICalibration",
    "svi_total_variance",
    "svi_implied_vol",
    "durrleman_g",
    "check_butterfly_arbitrage",
    "check_calendar_arbitrage",
    "calibrate_svi_slice",
    "demo_equity_smile",
    "generate_html_report",
]
