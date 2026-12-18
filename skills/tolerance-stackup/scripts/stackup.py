#!/usr/bin/env python3
"""1-D tolerance stack-up: worst-case, RSS, and Monte Carlo.

Input CSV columns: name,nominal,plus,minus,direction[,dist][,cpk]
  direction: +1 or -1 (sense of the dimension around the loop)
  plus/minus: positive numbers (e.g. 0.05,0.05 for +/-0.05)
  dist: normal (default) | uniform | triangular
  cpk:  process capability for normal dists (default 1.0 -> tol = 3 sigma)

Usage:
  python stackup.py chain.csv --lsl 0.1 --usl 0.6 --out stack
Outputs <out>.json and <out>_contrib.png / <out>_hist.png.
"""
import argparse
import csv
import json
import math
import os

import numpy as np


def _finite(value, name, *, minimum=None, positive=False):
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric (got {value!r})")
    if not math.isfinite(x):
        raise ValueError(f"{name} must be finite (got {value!r})")
    if positive and x <= 0:
        raise ValueError(f"{name} must be > 0 (got {x})")
    if minimum is not None and x < minimum:
        raise ValueError(f"{name} must be >= {minimum} (got {x})")
    return x


def load(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"name", "nominal", "plus", "minus", "direction"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"CSV must contain columns: name,nominal,plus,minus,direction[,dist][,cpk]")
        for i, r in enumerate(reader, start=2):
            name = (r.get("name") or "").strip()
            if not name:
                raise ValueError(f"row {i}: name must not be empty")
            direction = _finite(r.get("direction"), f"row {i} direction")
            if direction not in (-1.0, 1.0):
                raise ValueError(f"row {i}: direction must be +1 or -1 (got {direction})")
            plus = _finite(r.get("plus"), f"row {i} plus", minimum=0)
            minus = _finite(r.get("minus"), f"row {i} minus", minimum=0)
            if r.get("plus") is None or r.get("minus") is None:
                raise ValueError(f"row {i}: plus and minus are required")
            dist = (r.get("dist") or "normal").strip().lower()
            if dist not in ("normal", "uniform", "triangular"):
                raise ValueError(f"row {i}: dist must be normal, uniform or triangular (got {dist!r})")
            raw_cpk = r.get("cpk")
            cpk = 1.0 if raw_cpk is None or str(raw_cpk).strip() == "" else _finite(raw_cpk, f"row {i} cpk", positive=True)
            rows.append(dict(
                name=name, nominal=_finite(r.get("nominal"), f"row {i} nominal"),
                plus=plus, minus=minus, direction=direction, dist=dist,
                cpk=cpk))
    if not rows:
        raise ValueError("CSV contains no tolerance rows")
    return rows


def analyse(rows, lsl, usl, n=200_000, seed=0):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n (Monte Carlo samples) must be an integer >= 1")
    for label, value in (("lsl", lsl), ("usl", usl)):
        if value is not None and not math.isfinite(value):
            raise ValueError(f"{label} must be finite")
    if lsl is not None and usl is not None and lsl >= usl:
        raise ValueError("lsl must be strictly less than usl")
    rng = np.random.default_rng(seed)
    nominal_gap = sum(r["direction"] * r["nominal"] for r in rows)
    # Mean shift for asymmetric tolerances
    mean_gap = sum(r["direction"] * (r["nominal"] + (r["plus"] - r["minus"]) / 2) for r in rows)
    part_half = [(r["plus"] + r["minus"]) / 2 for r in rows]
    half = [abs(r["direction"]) * h for r, h in zip(rows, part_half)]  # effect on gap
    wc = sum(half)
    rss = math.sqrt(sum(h ** 2 for h in half))
    samples = np.zeros(n)
    for r, h in zip(rows, part_half):
        mu = r["nominal"] + (r["plus"] - r["minus"]) / 2
        if r["dist"] == "uniform":
            x = rng.uniform(mu - h, mu + h, n)
        elif r["dist"] == "triangular":
            x = rng.triangular(mu - h, mu, mu + h, n)
        else:
            sigma = h / (3 * r["cpk"])  # cpk > 0 validated in load()
            x = rng.normal(mu, sigma, n)
        samples += r["direction"] * x
    res = {
        "nominal_gap": nominal_gap, "mean_gap": mean_gap,
        "worst_case": {"min": mean_gap - wc, "max": mean_gap + wc, "half_range": wc},
        "rss": {"min": mean_gap - rss, "max": mean_gap + rss, "half_range": rss},
        "monte_carlo": {"n": n, "mean": float(samples.mean()), "std": float(samples.std()),
                        "p0.135": float(np.percentile(samples, 0.135)),
                        "p99.865": float(np.percentile(samples, 99.865))},
        "contributors": sorted(
            [{"name": r["name"], "half_tol": h,
              "pct_rss": 100 * h ** 2 / rss ** 2 if rss > 0 else 0.0}
             for r, h in zip(rows, half)], key=lambda d: -d["pct_rss"]),
        "status": "SCREENING_ONLY",
        "design_code": "screening",
        "evidence_maturity": "L1 analytic + Monte Carlo screening",
        "method": "Worst-case envelope, RSS (normal-tolerance assumption), Monte Carlo sampling",
        "limitations": ("Screening only. RSS treats half-tolerance as 3 sigma for every row; "
                        "it is not the exact variance for uniform/triangular rows or asymmetric "
                        "tolerances. Monte Carlo assumes independent rows and the stated "
                        "distribution; real processes can be correlated, biased or non-stationary. "
                        "No statistical confidence for tiny reject rates (ppm estimates at "
                        "reasonable n have large relative uncertainty); not a certified tolerance "
                        "or process-capability appraisal. Verify distribution, sample size, "
                        "measurement uncertainty and project tolerancing standard."),
    }
    if lsl is not None or usl is not None:
        lo = -np.inf if lsl is None else lsl
        hi = np.inf if usl is None else usl
        fail = float(np.mean((samples < lo) | (samples > hi)))
        res["spec"] = {"lsl": lsl, "usl": usl,
                       "worst_case_ok": (lsl is None or mean_gap - wc >= lsl) and (usl is None or mean_gap + wc <= usl),
                       "rss_ok": (lsl is None or mean_gap - rss >= lsl) and (usl is None or mean_gap + rss <= usl),
                       "mc_reject_rate": fail, "mc_reject_ppm": fail * 1e6}
    return res, samples


def plot(res, samples, out, lsl, usl):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = res["contributors"]
    fig, ax = plt.subplots(figsize=(7, 0.4 * len(c) + 1.5))
    ax.barh([d["name"] for d in c][::-1], [d["pct_rss"] for d in c][::-1], color="#3b6ea5")
    ax.set_xlabel("% contribution to RSS variance")
    ax.set_title("Tolerance contributors")
    fig.tight_layout()
    fig.savefig(f"{out}_contrib.png", dpi=150)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(samples, bins=120, color="#3b6ea5", alpha=0.8)
    for v, lab in ((lsl, "LSL"), (usl, "USL")):
        if v is not None:
            ax.axvline(v, color="#c0392b", ls="--")
            ax.text(v, ax.get_ylim()[1] * 0.95, lab, color="#c0392b", ha="center")
    ax.set_xlabel("Gap")
    ax.set_title("Monte Carlo gap distribution")
    fig.tight_layout()
    fig.savefig(f"{out}_hist.png", dpi=150)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--lsl", type=float)
    p.add_argument("--usl", type=float)
    p.add_argument("--n", type=int, default=200_000)
    p.add_argument("--out", default="stack")
    a = p.parse_args()
    try:
        rows = load(a.csv)
        res, s = analyse(rows, a.lsl, a.usl, a.n)
    except ValueError as exc:
        p.error(str(exc))
    parent = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(parent, exist_ok=True)
    plot(res, s, a.out, a.lsl, a.usl)
    with open(f"{a.out}.json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False, allow_nan=False)
    print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
