"""Unit tests for svi_vol_lab."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from svi_vol_lab import (
    SVIParams,
    calibrate_svi_slice,
    check_butterfly_arbitrage,
    check_calendar_arbitrage,
    demo_equity_smile,
    durrleman_g,
    generate_html_report,
    svi_implied_vol,
    svi_total_variance,
)


class TestSVIVolLab(unittest.TestCase):
    def test_svi_total_variance_atm_value(self) -> None:
        p = SVIParams(a=0.02, b=0.10, rho=-0.5, m=0.0, sigma=0.10)
        # At k = m = 0: w(0) = a + b*sigma = 0.03
        self.assertAlmostEqual(svi_total_variance(0.0, p), 0.03, places=10)
        self.assertAlmostEqual(svi_implied_vol(0.0, 1.0, p), 0.03 ** 0.5, places=10)

    def test_calibrate_recovers_demo_smile_sub_basis_point(self) -> None:
        t, ks, ivs = demo_equity_smile()
        cal = calibrate_svi_slice(t, ks, ivs)
        self.assertLess(cal.rmse_iv, 0.002)
        self.assertTrue(cal.butterfly_free)
        self.assertLess(cal.params.rho, -0.2)

    def test_butterfly_arbitrage_check_passes_for_clean_slice(self) -> None:
        p = SVIParams(a=0.015, b=0.08, rho=-0.6, m=0.0, sigma=0.15)
        ok, min_g = check_butterfly_arbitrage(p)
        self.assertTrue(ok)
        self.assertGreater(min_g, 0.0)
        self.assertGreater(durrleman_g(0.0, p), 0.0)

    def test_calendar_arbitrage_detects_crossed_slices(self) -> None:
        short_s = SVIParams(a=0.02, b=0.06, rho=-0.5, m=0.0, sigma=0.12)
        long_ok = SVIParams(a=0.04, b=0.08, rho=-0.5, m=0.0, sigma=0.14)
        long_bad = SVIParams(a=0.01, b=0.05, rho=-0.5, m=0.0, sigma=0.12)
        ok_good, gap_good = check_calendar_arbitrage(short_s, long_ok)
        ok_bad, gap_bad = check_calendar_arbitrage(short_s, long_bad)
        self.assertTrue(ok_good)
        self.assertGreater(gap_good, 0.0)
        self.assertFalse(ok_bad)
        self.assertLess(gap_bad, 0.0)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            calibrate_svi_slice(-0.5, [0.0] * 5, [0.2] * 5)
        with self.assertRaises(ValueError):
            calibrate_svi_slice(0.5, [0.0, 0.1], [0.2, 0.2])

    def test_warm_svg_html_report_generation(self) -> None:
        t, ks, ivs = demo_equity_smile()
        cal = calibrate_svi_slice(t, ks, ivs)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "svi.html"
            doc = generate_html_report(cal, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Gatheral Raw SVI", doc)


if __name__ == "__main__":
    unittest.main()
