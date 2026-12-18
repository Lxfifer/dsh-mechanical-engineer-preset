#!/usr/bin/env python3
"""Ashby-style material selection.

  python rank_materials.py --index stiff-beam [--minimize-cost] [--Tmin 120]
                   [--sy-min 100] [--exclude ceramic,natural] [--top 8] [--out sel]

Ranks materials in references/materials.csv by the performance index
(larger is better), applies hard constraints, writes <out>.json, <out>_chart.png.
"""
import argparse
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "..", "references", "materials.csv")

# index: (formula on E [Pa], sy [Pa], rho, description)
INDICES = {
    "stiff-tie": (lambda m: m["E"] / m["rho"], "E/rho", "light stiff tie (tension member)"),
    "stiff-beam": (lambda m: m["E"] ** 0.5 / m["rho"], "E^1/2/rho", "light stiff beam, free section size"),
    "stiff-panel": (lambda m: m["E"] ** (1 / 3) / m["rho"], "E^1/3/rho", "light stiff plate, free thickness"),
    "strong-tie": (lambda m: m["sy"] / m["rho"], "sy/rho", "light strong tie"),
    "strong-beam": (lambda m: m["sy"] ** (2 / 3) / m["rho"], "sy^2/3/rho", "light strong beam"),
    "strong-panel": (lambda m: m["sy"] ** 0.5 / m["rho"], "sy^1/2/rho", "light strong plate"),
    "spring": (lambda m: m["sy"] ** 2 / m["E"], "sy^2/E", "max elastic energy per volume"),
    "light-spring": (lambda m: m["sy"] ** 2 / (m["E"] * m["rho"]), "sy^2/(E rho)", "max elastic energy per mass"),
    "flexure-hinge": (lambda m: m["sy"] / m["E"], "sy/E", "elastic hinge / snap fit"),
    "damage-tolerant": (lambda m: m["KIC"] / m["sy"], "KIC/sy", "leak-before-break, flaw tolerance"),
    "heat-spreader": (lambda m: m["k"] / m["rho"], "k/rho", "light heat spreader"),
    "thermal-stability": (lambda m: m["k"] / m["alpha"], "k/alpha", "minimum thermal distortion"),
}


def load():
    rows = []
    required = ("name", "family", "E_GPa", "rho_kg_m3", "sy_MPa", "KIC_MPa_sqrtm",
                "cost_usd_kg", "k_W_mK", "alpha_ue_K", "Tmax_C", "notes")

    def num(r, key, *, positive=False, allow_zero=True):
        try:
            value = float(r[key])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"materials.csv row {r.get('name', '?')!r}: {key} must be numeric")
        if not math.isfinite(value):
            raise ValueError(f"materials.csv row {r.get('name', '?')!r}: {key} must be finite")
        if positive and value <= 0:
            raise ValueError(f"materials.csv row {r.get('name', '?')!r}: {key} must be > 0")
        if not allow_zero and value < 0:
            raise ValueError(f"materials.csv row {r.get('name', '?')!r}: {key} must be >= 0")
        return value

    with open(DB, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(required).issubset(reader.fieldnames):
            raise ValueError("materials.csv is missing required columns")
        for r in reader:
            if not (r.get("name") or "").strip() or not (r.get("family") or "").strip():
                raise ValueError("materials.csv: name and family are required")
            rows.append({"name": r["name"], "family": r["family"],
                         "E": num(r, "E_GPa", positive=True) * 1e9,
                         "rho": num(r, "rho_kg_m3", positive=True),
                         "sy": num(r, "sy_MPa", positive=True) * 1e6,
                         "KIC": num(r, "KIC_MPa_sqrtm", allow_zero=False),
                         "cost": num(r, "cost_usd_kg", positive=True),
                         "k": num(r, "k_W_mK", allow_zero=False),
                         "alpha": num(r, "alpha_ue_K"),
                         "Tmax": num(r, "Tmax_C"),
                         "notes": r["notes"]})
    if not rows:
        raise ValueError("materials.csv contains no material rows")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--index", required=True, choices=INDICES)
    p.add_argument("--minimize-cost", action="store_true", help="divide index by cost/kg (per-mass indices)")
    p.add_argument("--Tmin", type=float, help="required service temperature C")
    p.add_argument("--sy-min", type=float, help="MPa")
    p.add_argument("--E-min", type=float, help="GPa")
    p.add_argument("--KIC-min", type=float)
    p.add_argument("--exclude", default="", help="comma list of families")
    p.add_argument("--top", type=int, default=8)
    p.add_argument("--out", default="selection")
    a = p.parse_args()
    try:
        if a.top < 1:
            raise ValueError("--top must be >= 1")
        for label, value in (("Tmin", a.Tmin), ("sy-min", a.sy_min), ("E-min", a.E_min), ("KIC-min", a.KIC_min)):
            if value is not None and not math.isfinite(value):
                raise ValueError(f"--{label} must be finite")
        for label in ("sy_min", "E_min", "KIC_min"):
            if getattr(a, label) is not None and getattr(a, label) < 0:
                raise ValueError(f"--{label.replace('_', '-')} must be >= 0")
        if not a.out:
            raise ValueError("--out must not be empty")
        materials = load()
    except ValueError as exc:
        p.error(str(exc))

    fn, formula, desc = INDICES[a.index]
    excl = {s.strip() for s in a.exclude.split(",") if s.strip()}
    passed, rejected = [], []
    for m in materials:
        why = []
        if m["family"] in excl: why.append("family excluded")
        if a.Tmin is not None and m["Tmax"] < a.Tmin: why.append(f"Tmax {m['Tmax']}C < {a.Tmin}")
        if a.sy_min is not None and m["sy"] / 1e6 < a.sy_min: why.append("sy too low")
        if a.E_min is not None and m["E"] / 1e9 < a.E_min: why.append("E too low")
        if a.KIC_min is not None and m["KIC"] < a.KIC_min: why.append("KIC too low")
        if a.index == "thermal-stability" and m["alpha"] <= 0:
            why.append("alpha <= 0: anisotropic zero/negative expansion cannot use scalar k/alpha index")
        if why:
            rejected.append({"name": m["name"], "reasons": why})
            continue
        M = fn(m)
        if a.minimize_cost:
            M /= m["cost"]
        passed.append({"name": m["name"], "family": m["family"], "index": M, "notes": m["notes"],
                       "E_GPa": m["E"] / 1e9, "sy_MPa": m["sy"] / 1e6, "rho": m["rho"],
                       "cost_usd_kg": m["cost"]})
    passed.sort(key=lambda d: -d["index"])
    best = passed[0]["index"] if passed else 1
    for d in passed:
        d["relative"] = d["index"] / best
    res = {"index": a.index, "formula": formula + (" / Cm" if a.minimize_cost else ""),
           "meaning": desc, "ranked": passed[: a.top], "rejected": rejected,
           "status": "SCREENING_ONLY", "design_code": "screening",
           "evidence_maturity": "L0 typical-property screening (handbook-style database)",
           "method": "Ashby-style performance-index ranking with passed hard constraints",
           "limitations": ("Screening only. The bundled materials.csv contains typical handbook-style "
                           "values, not qualified allowables for a specific product, supplier, "
                           "heat treatment, direction, temperature or corrosion environment. "
                           "Indices assume the stated ideal geometry/scaling and independent "
                           "properties; check ductility, toughness, fatigue, creep, weldability, "
                           "manufacturability, availability, cost model and applicable GB/T, ISO or "
                           "customer material specifications separately. Empty ranked list means no "
                           "material passed these simple filters, not proof that none exists.")}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"metal": "#3b6ea5", "polymer": "#e08a2c", "composite": "#2e8b57",
              "ceramic": "#8e44ad", "natural": "#8b5a2b"}
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    for d in passed:
        ax.scatter(d["rho"], d["E_GPa"], s=60, color=colors.get(d["family"], "gray"))
        if d in passed[: a.top]:
            ax.annotate(d["name"], (d["rho"], d["E_GPa"]), fontsize=7, xytext=(4, 2), textcoords="offset points")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Density (kg/m³)"); ax.set_ylabel("Young's modulus (GPa)")
    ax.set_title(f"E–ρ chart, top {a.top} by {res['formula']} labelled")
    if not passed:
        ax.text(0.5, 0.5, "No material passed constraints", transform=ax.transAxes, ha="center")
    for fam, c in colors.items():
        ax.scatter([], [], color=c, label=fam)
    ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f"{a.out}_chart.png", dpi=150)
    with open(f"{a.out}.json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False, allow_nan=False)
    print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
