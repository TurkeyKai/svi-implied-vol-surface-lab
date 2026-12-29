# Gatheral Raw SVI Implied Volatility Surface Lab (`svi-implied-vol-surface-lab`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** equity/index derivatives desk toolkit implementing **Gatheral's Raw SVI** volatility smile calibration ($w(k) = a + b(\rho(k-m) + \sqrt{(k-m)^2 + \sigma^2})$), **Durrleman butterfly-arbitrage density checks ($g(k) \ge 0$)**, **calendar-spread arbitrage checks**, and warm SVG smile diagnostics.  
> 零依赖纯 Python 衍生品隐含波动率曲面工具，完整实现 **Gatheral Raw SVI 微笑拟合**、**Durrleman 蝶式无套利检验 ($g(k)\ge 0$)**、**跨期日历套利检验**与暖色调 SVG 拟合报告。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
# 1. Clone and enter the repository | 克隆仓库
git clone https://github.com/TurkeyKai/svi-implied-vol-surface-lab.git
cd svi-implied-vol-surface-lab

# 2. Run all 6 unit tests | 运行全部单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 3. Calibrate the equity index smile & generate warm SVG report | 拟合微笑并生成报告
PYTHONPATH=src python3 -m svi_vol_lab --report docs/sample_svi_report.html
open docs/sample_svi_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
