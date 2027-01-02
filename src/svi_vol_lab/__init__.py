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
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_svi_via_lm_studio
from .report import generate_html_report

__all__ = [
    "DEFAULT_LM_STUDIO_URL",
    "SVIParams",
    "SVICalibration",
    "svi_total_variance",
    "svi_implied_vol",
    "durrleman_g",
    "check_butterfly_arbitrage",
    "check_calendar_arbitrage",
    "calibrate_svi_slice",
    "demo_equity_smile",
    "explain_svi_via_lm_studio",
    "generate_html_report",
]
