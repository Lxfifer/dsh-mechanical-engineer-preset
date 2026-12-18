#!/usr/bin/env python3
"""Offline integrity checks for the preset bundle (stdlib; PyYAML optional)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILLS = [
    "mechanical-cad-engineering", "machine-element-sizing", "tolerance-stackup",
    "quick-fea", "material-selection", "thermal-fluids-calc", "linkage-synthesis",
    "parametric-part-cad", "sketch-to-cad", "drawing-gdt-review", "dfm-review",
    "design-review-package", "engineering-calc-report", "mechanical-teardown",
]
REQUIREMENT_GROUPS = ["core", "thermal", "cad", "fea", "windows-cad", "dev"]
REQUIRED_FILES = [
    "LICENSE", "README.md", "RELEASE_NOTES.md", "AGENTS.md.example",
    "requirements/core.txt", "requirements/thermal.txt", "requirements/cad.txt",
    "requirements/fea.txt", "requirements/windows-cad.txt", "requirements/dev.txt",
    "scripts/install.ps1", "scripts/install.sh", "scripts/doctor.py",
    "scripts/validate_repo.py", "scripts/install-skills.ps1", "scripts/install-skills.sh",
    ".github/workflows/ci.yml",
]


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    passed = 0

    def check(condition: bool, message: str) -> None:
        nonlocal passed
        if condition:
            passed += 1
        else:
            errors.append(message)

    for rel in REQUIRED_FILES:
        check((ROOT / rel).is_file(), f"required file missing: {rel}")

    # package.json
    version = None
    try:
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        version = pkg.get("version")
        check(isinstance(version, str) and bool(re.fullmatch(r"\d+\.\d+\.\d+", version)),
              "package.json: invalid/missing semver version")
        check(pkg.get("name") == "@local/dsh-mechanical-engineer-preset",
              "package.json: unexpected package name")
        check(pkg.get("license") == "MIT", "package.json: license must be MIT")
        check("dsh-mechanical-engineer-preset" in str(pkg.get("repository", {}).get("url", "")),
              "package.json: repository url missing")
        patch = pkg.get("dsh", {}).get("bundle", {}).get("patch")
        check(patch == "./cordis.patch.yml", "package.json: dsh.bundle.patch must be ./cordis.patch.yml")
        if patch:
            check((ROOT / patch).resolve().is_file(), f"package.json: patch target missing: {patch}")
    except Exception as exc:
        errors.append(f"package.json unreadable/invalid JSON: {exc}")

    # cordis.patch.yml: DSH uses custom !!js tags, so only validate YAML syntax.
    cordis = ROOT / "cordis.patch.yml"
    if cordis.is_file():
        try:
            import yaml  # type: ignore
        except ImportError:
            warnings.append("PyYAML not installed; cordis.patch.yml syntax not checked")
        else:
            try:
                doc = yaml.compose(cordis.read_text(encoding="utf-8"), Loader=yaml.SafeLoader)
                check(isinstance(doc, (yaml.MappingNode, yaml.SequenceNode)),
                      "cordis.patch.yml: top-level YAML is not a mapping/sequence")
            except Exception as exc:
                errors.append(f"cordis.patch.yml invalid YAML: {exc}")
    else:
        errors.append("cordis.patch.yml missing")

    # Skills and frontmatter
    skill_root = ROOT / "skills"
    actual = sorted(p.name for p in skill_root.iterdir() if p.is_dir()) if skill_root.is_dir() else []
    check(actual == sorted(EXPECTED_SKILLS),
          f"skills directory mismatch: expected {len(EXPECTED_SKILLS)}, actual {len(actual)}")
    for name in EXPECTED_SKILLS:
        skill_md = skill_root / name / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"missing skill file: {skill_md.relative_to(ROOT)}")
            continue
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        ok_fm = len(lines) >= 4 and lines[0].strip() == "---"
        end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
        fm_ok = False
        if ok_fm and end is not None:
            fm = "\n".join(lines[1:end])
            fm_ok = bool(re.search(rf"(?m)^name:\s*{re.escape(name)}\s*$", fm)) and bool(
                re.search(r"(?m)^description:\s*\S", fm))
        check(fm_ok, f"{name}/SKILL.md: missing/invalid name or description frontmatter")
        check(len(lines) > (end or 0) + 1, f"{name}/SKILL.md: empty skill body")

        for forbidden in ("__pycache__",):
            if (skill_root / name / forbidden).exists():
                warnings.append(f"{name}: contains {forbidden} (ignored by git, clean before release archive)")

    # Requirements groups and local -r includes
    for group in REQUIREMENT_GROUPS:
        req = ROOT / "requirements" / f"{group}.txt"
        if not req.is_file():
            continue
        for raw in req.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if line.startswith("-r "):
                target = line[3:].strip()
                check((req.parent / target).is_file(), f"requirements/{group}.txt: include not found: {target}")
            else:
                check(bool(re.match(r"^[A-Za-z0-9_.\-\[\],]+(==|>=|<=|~=|!=|>|<)", line)),
                      f"requirements/{group}.txt: suspicious requirement line: {line}")
    try:
        core = (ROOT / "requirements" / "core.txt").read_text(encoding="utf-8").lower()
        for pkg in ("numpy", "scipy", "matplotlib", "pint", "pyyaml"):
            check(pkg in core, f"requirements/core.txt missing {pkg}")
    except Exception as exc:
        errors.append(f"cannot read requirements/core.txt: {exc}")

    # Documentation links / version consistency
    try:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in ("scripts/install.ps1", "scripts/install.sh", "scripts/doctor.py",
                       "requirements/", "tests/test_calculators.py"):
            check(needle in readme, f"README.md does not document {needle}")
        if version:
            notes = (ROOT / "RELEASE_NOTES.md").read_text(encoding="utf-8")
            check(f"## v{version}" in notes, f"RELEASE_NOTES.md has no section for version {version}")
    except Exception as exc:
        errors.append(f"documentation check failed: {exc}")

    # Installer safety guards (static assertions)
    for rel in ("scripts/install.ps1", "scripts/install.sh"):
        try:
            text = (ROOT / rel).read_text(encoding="utf-8")
        except Exception:
            continue
        check("bak-" in text, f"{rel}: no timestamped backup logic found")
        check("mcp-manager" not in text, f"{rel}: must not edit mcp-manager directly")
        if rel.endswith(".ps1"):
            # Windows PowerShell 5.1 reads BOM-less scripts using the ANSI code page.
            try:
                raw = (ROOT / rel).read_bytes()
                raw.decode("ascii")
            except UnicodeDecodeError:
                errors.append(f"{rel}: contains non-ASCII text; keep it ASCII for Windows PowerShell 5.1")
        else:
            check("set -euo pipefail" in text, f"{rel}: missing strict mode")

    for err in errors:
        print(f"[FAIL] {err}")
    for warn in warnings:
        print(f"[WARN] {warn}")
    print(f"validate_repo: {passed} checks passed, {len(warnings)} warning(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
