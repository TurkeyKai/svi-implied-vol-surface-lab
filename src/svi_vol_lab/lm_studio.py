"""Zero-dependency local LM Studio client for Gatheral SVI Volatility Surface."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .engine import SVICalibration

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(cal: SVICalibration) -> str:
    p = cal.params
    return (
        "Offline Vol Surface Desk Note (LM Studio not detected):\n"
        f"- T={cal.maturity:.2f}y | RMSE={cal.rmse_iv*10000:.2f} bps | Skew(rho)={p.rho:+.3f}.\n"
        f"- Butterfly Arbitrage-Free={cal.butterfly_free} (min Durrleman g={cal.min_durrleman_g:.4f})."
    )


def explain_svi_via_lm_studio(
    cal: SVICalibration,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    p = cal.params
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are an Equity Vol Surface Quant. Summarize Raw SVI fit RMSE, skew (rho), and Durrleman butterfly arbitrage checks in 3 crisp bullets."},
                {"role": "user", "content": f"T={cal.maturity:.2f}y, RMSE={cal.rmse_iv*10000:.2f}bps, rho={p.rho:+.3f}, ButterflyFree={cal.butterfly_free}, min_g={cal.min_durrleman_g:.4f}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(cal), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(cal), False)
