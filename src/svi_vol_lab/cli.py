"""CLI for Gatheral Raw SVI Volatility Surface Lab."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import calibrate_svi_slice, demo_equity_smile
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_svi_via_lm_studio
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Gatheral Raw SVI Implied Volatility Surface Calibration")
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None, help="Output path for warm editorial HTML report")
    args = parser.parse_args(argv)

    t, ks, ivs = demo_equity_smile()
    cal = calibrate_svi_slice(t, ks, ivs)
    p = cal.params
    print(f"=== Gatheral Raw SVI Calibration (T={t:.2f}y) ===")
    print(f"  a={p.a:.5f} | b={p.b:.5f} | rho={p.rho:+.4f} | m={p.m:+.5f} | sigma={p.sigma:.5f}")
    print(f"  IV RMSE = {cal.rmse_iv * 10000:.2f} bps | Butterfly-Free = {cal.butterfly_free} (min g={cal.min_durrleman_g:.4f})")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_svi_via_lm_studio(cal, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report is not None:
        generate_html_report(cal, briefing=brief, used_lm_studio=live, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
