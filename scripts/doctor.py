#!/usr/bin/env python3
"""Read-only environment check for the mechanical design preset.

Usage:
  python scripts/doctor.py           # human-readable report
  python scripts/doctor.py --json    # machine-readable report

Exit code is 1 only for repo/preset integrity or Python-version failures.
Missing optional calculation/CAD packages and missing MCP servers are WARN/SKIP,
because they depend on which skills and CAD software the user wants to use.
"""
import argparse
import importlib.util
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED_SKILLS = {
    "mechanical-cad-engineering", "machine-element-sizing", "tolerance-stackup",
    "quick-fea", "material-selection", "thermal-fluids-calc", "linkage-synthesis",
    "parametric-part-cad", "sketch-to-cad", "drawing-gdt-review", "dfm-review",
    "design-review-package", "engineering-calc-report", "mechanical-teardown",
}
PACKAGES = {
    "numpy": "core", "scipy": "core", "matplotlib": "core", "pint": "core", "yaml": "core (PyYAML)",
    "CoolProp": "thermal", "cadquery": "cad", "ezdxf": "cad", "fitz": "cad (PyMuPDF)",
    "PIL": "cad (Pillow)", "reportlab": "cad", "openpyxl": "cad",
    "gmsh": "fea", "skfem": "fea (scikit-fem)", "meshio": "fea",
    "pypdf": "optional (PDF)", "pydantic": "optional", "win32com": "windows-cad (pywin32)",
}


def add(rows, level, name, detail):
    rows.append({"level": level, "check": name, "detail": detail})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--skills-dir", default=None, help="installed skills dir to check (default: <repo>/skills)")
    args = ap.parse_args()
    rows = []

    v = sys.version_info
    if (3, 10) <= (v.major, v.minor) <= (3, 12):
        add(rows, "PASS", "python", f"{sys.version.split()[0]} ({sys.executable})")
    else:
        add(rows, "FAIL", "python", f"{sys.version.split()[0]}: this project targets Python 3.10–3.12; install a supported interpreter")

    package_json = os.path.join(ROOT, "package.json")
    cordis = os.path.join(ROOT, "cordis.patch.yml")
    try:
        with open(package_json, encoding="utf-8") as f:
            pkg = json.load(f)
        if pkg.get("dsh", {}).get("bundle", {}).get("patch") != "./cordis.patch.yml":
            raise ValueError("dsh.bundle.patch must point to ./cordis.patch.yml")
        add(rows, "PASS", "package.json", f"{pkg.get('name')} {pkg.get('version')}")
    except Exception as exc:
        add(rows, "FAIL", "package.json", str(exc))
    if not os.path.isfile(cordis):
        add(rows, "FAIL", "cordis.patch.yml", "missing")
    else:
        yaml_spec = importlib.util.find_spec("yaml")
        if yaml_spec:
            try:
                import yaml
                with open(cordis, encoding="utf-8") as f:
                    # cordis.patch.yml uses DSH's custom !!js tags. compose()
                    # validates YAML syntax without executing or resolving tags.
                    doc = yaml.compose(f, Loader=yaml.SafeLoader)
                if not isinstance(doc, (yaml.MappingNode, yaml.SequenceNode)):
                    raise ValueError("YAML did not parse to an object/list")
                add(rows, "PASS", "cordis.patch.yml", "YAML syntax parsed (DSH !!js tags accepted, not executed)")
            except Exception as exc:
                add(rows, "FAIL", "cordis.patch.yml", f"YAML parse failed: {exc}")
        else:
            add(rows, "WARN", "cordis.patch.yml", "PyYAML not installed; syntax not parsed (file exists)")

    skills_dir = os.path.abspath(args.skills_dir) if args.skills_dir else os.path.join(ROOT, "skills")
    missing = [s for s in sorted(REQUIRED_SKILLS)
               if not os.path.isfile(os.path.join(skills_dir, s, "SKILL.md"))]
    if missing:
        add(rows, "FAIL", "skills", f"{len(REQUIRED_SKILLS) - len(missing)}/{len(REQUIRED_SKILLS)} found in {skills_dir}; missing: {', '.join(missing)}")
    else:
        add(rows, "PASS", "skills", f"{len(REQUIRED_SKILLS)}/{len(REQUIRED_SKILLS)} SKILL.md files found in {skills_dir}")

    mech_python = os.environ.get("MECH_PYTHON")
    if mech_python:
        if os.path.isfile(mech_python) or shutil.which(mech_python):
            add(rows, "PASS", "MECH_PYTHON", mech_python)
        else:
            add(rows, "WARN", "MECH_PYTHON", f"set to {mech_python!r}, but executable was not found")
    else:
        add(rows, "WARN", "MECH_PYTHON", "not set; examples in SKILL.md will not resolve automatically. Set it to the venv Python path.")

    for module, label in PACKAGES.items():
        present = importlib.util.find_spec(module) is not None
        if present:
            add(rows, "PASS", f"python:{module}", f"installed ({label})")
        else:
            level = "WARN" if label.startswith(("core", "thermal", "cad", "fea", "windows-cad")) else "SKIP"
            add(rows, level, f"python:{module}", f"not installed ({label}); install only the requirements group you need")

    node = shutil.which("node")
    if node:
        add(rows, "PASS", "node", node)
    else:
        add(rows, "WARN", "node", "Node.js not found; not needed for Python calculators, needed for some MCP/install helpers")

    # Verify workspace write access without leaving a file behind.
    try:
        with tempfile.NamedTemporaryFile(prefix=".cad-doctor-", dir=os.getcwd(), delete=True) as f:
            f.write(b"ok")
        add(rows, "PASS", "cwd-writable", os.getcwd())
    except Exception as exc:
        add(rows, "WARN", "cwd-writable", f"{os.getcwd()}: {exc}")

    # CAD availability checks are hints only; real validation needs licensed running software + MCP.
    for key, title in (("SOLIDWORKS_EXE", "SolidWorks"), ("AUTOCAD_EXE", "AutoCAD")):
        path = os.environ.get(key)
        if path and os.path.isfile(path):
            add(rows, "PASS", title, path)
        elif path:
            add(rows, "WARN", title, f"{key}={path!r} does not exist")
        else:
            add(rows, "SKIP", title, f"{key} not set; GUI/MCP compatibility must be verified on your machine")

    summary = {level: sum(1 for r in rows if r["level"] == level) for level in ("PASS", "WARN", "SKIP", "FAIL")}
    if args.json:
        print(json.dumps({"summary": summary, "checks": rows}, indent=2, ensure_ascii=False))
    else:
        for r in rows:
            print(f"[{r['level']}] {r['check']}: {r['detail']}")
        print("\nSummary: " + " ".join(f"{k}={v}" for k, v in summary.items()))
    return 1 if summary["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
