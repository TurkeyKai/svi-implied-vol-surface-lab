"""Warm editorial HTML + SVG report for Gatheral Raw SVI Volatility Surface."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import SVICalibration


def _smile_svg(cal: SVICalibration) -> str:
    w, h = 760, 290
    pad_l, pad_r, pad_t, pad_b = 58, 24, 24, 42
    k_min, k_max = min(cal.log_moneyness), max(cal.log_moneyness)
    v_min = min(min(cal.market_iv), min(cal.fitted_iv)) * 0.9
    v_max = max(max(cal.market_iv), max(cal.fitted_iv)) * 1.08

    def sx(k: float) -> float:
        return pad_l + ((k - k_min) / max(1e-6, k_max - k_min)) * (w - pad_l - pad_r)

    def sy(v: float) -> float:
        return pad_t + ((v_max - v) / max(1e-6, v_max - v_min)) * (h - pad_t - pad_b)

    pts_str = " ".join(f"{sx(k):.1f},{sy(v):.1f}" for k, v in zip(cal.log_moneyness, cal.fitted_iv))
    dots = "".join(
        f'<circle cx="{sx(k):.1f}" cy="{sy(v):.1f}" r="4.5" fill="#7c2d12" stroke="#fffcf8" stroke-width="1.5"/>'
        for k, v in zip(cal.log_moneyness, cal.market_iv)
    )
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{pts_str}" fill="none" stroke="#c2410c" stroke-width="2.8"/>'
        f'{dots}'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Log-Moneyness k = ln(K / F)</text>'
        f'</svg>'
    )


def generate_html_report(
    cal: SVICalibration,
    briefing: Optional[str] = None,
    used_lm_studio: bool = False,
    output_path: Optional[Path] = None,
) -> str:
    brief_html = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_html = f'<div style="margin-top:16px;padding:14px;background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;"><h2>Vol Surface Desk Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;">{briefing}</pre></div>'
    p = cal.params
    rows = "".join(
        f"<tr><td>{k:+.2f}</td><td>{m * 100:.2f}%</td><td>{f * 100:.2f}%</td><td>{(f - m) * 10000:+.2f} bps</td></tr>"
        for k, m, f in zip(cal.log_moneyness, cal.market_iv, cal.fitted_iv)
    )
    status = "ARBITRAGE-FREE (g >= 0)" if cal.butterfly_free else "BUTTERFLY WARNING"
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Gatheral SVI Volatility Surface Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:20px;font-weight:700;color:#c2410c;margin-top:4px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Gatheral Raw SVI Volatility Surface Calibration</h1>
<p>T = {cal.maturity:.2f}y | a={p.a:.4f}, b={p.b:.4f}, &rho;={p.rho:+.3f}, m={p.m:+.4f}, &sigma;={p.sigma:.4f}</p>
<div class="kpis">
  <div class="kpi"><div class="lbl">Fit RMSE</div><div class="val">{cal.rmse_iv * 10000:.2f} bps</div></div>
  <div class="kpi"><div class="lbl">Skew (&rho;)</div><div class="val">{p.rho:+.3f}</div></div>
  <div class="kpi"><div class="lbl">Min Durrleman g(k)</div><div class="val">{cal.min_durrleman_g:.3f}</div></div>
  <div class="kpi"><div class="lbl">Butterfly Check</div><div class="val">{status}</div></div>
</div>
<h2>Market vs Calibrated SVI Implied Volatility Smile</h2>
{_smile_svg(cal)}
<h2>Strike-by-Strike Fit Diagnostics</h2>
<table><thead><tr><th>Log-Moneyness k</th><th>Market IV</th><th>SVI Fitted IV</th><th>Error</th></tr></thead>
<tbody>{rows}</tbody></table>
{brief_html}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
