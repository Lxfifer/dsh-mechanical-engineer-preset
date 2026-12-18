#!/usr/bin/env bash
# Safe installer/checker for Linux, macOS and Git Bash on Windows.
# Copies the 14 skills into ~/.dsh/skills. Existing folders are moved outside the
# scanned skills directory to <destination parent>/skill-backups/<timestamp>/.
# It NEVER edits DSH profile config or MCP servers. Register the bundle from DSH separately.
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"
src="$repo_root/skills"
dest="${HOME}/.dsh/skills"
skills_only=0
check_only=0
install_deps=0
venv="${HOME}/.dsh/cad-tools/venv-mech"
extras="core"
python_bin=""
expected="mechanical-cad-engineering machine-element-sizing tolerance-stackup quick-fea material-selection thermal-fluids-calc linkage-synthesis parametric-part-cad sketch-to-cad drawing-gdt-review dfm-review design-review-package engineering-calc-report mechanical-teardown"

usage() {
  cat <<'EOF'
Usage: bash scripts/install.sh [options] [destination]
  --destination DIR   Skills directory (default: ~/.dsh/skills)
  --skills-only       Copy skills only (skip bundle registration reminder)
  --check-only        Validate prerequisites/repo only; change nothing
  --install-deps      Create venv and pip install requirements groups
  --venv DIR          Venv directory for --install-deps
  --extras LIST       core,thermal,cad,fea,dev (default: core)
  --python PATH       Python 3.10–3.12 executable
  -h, --help          Show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --destination) [ $# -ge 2 ] || { echo "--destination needs a value" >&2; exit 2; }; dest="$2"; shift 2 ;;
    --skills-only) skills_only=1; shift ;;
    --check-only) check_only=1; shift ;;
    --install-deps) install_deps=1; shift ;;
    --venv) [ $# -ge 2 ] || { echo "--venv needs a value" >&2; exit 2; }; venv="$2"; shift 2 ;;
    --extras) [ $# -ge 2 ] || { echo "--extras needs a value" >&2; exit 2; }; extras="$2"; shift 2 ;;
    --python) [ $# -ge 2 ] || { echo "--python needs a value" >&2; exit 2; }; python_bin="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
    *) dest="$1"; shift ;;
  esac
done

echo "Mechanical design preset installer (repository: $repo_root)"
[ -d "$src" ] || { echo "skills directory not found: $src" >&2; exit 1; }
for f in package.json cordis.patch.yml README.md requirements/core.txt; do
  [ -f "$repo_root/$f" ] || { echo "repository file missing: $f" >&2; exit 1; }
done
for name in $expected; do
  [ -f "$src/$name/SKILL.md" ] || { echo "skill missing SKILL.md: $name" >&2; exit 1; }
done
echo "[OK] Repository structure: 14 skills, package.json, cordis.patch.yml"

find_python() {
  local candidates=()
  if [ -n "$python_bin" ]; then candidates=("$python_bin"); else candidates=(python3.11 python3.12 python3.10 python3 python); fi
  for cand in "${candidates[@]}"; do
    command -v "$cand" >/dev/null 2>&1 || continue
    ver="$("$cand" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || true)"
    case "$ver" in
      3.10|3.11|3.12) py="$(command -v "$cand")"; py_version="$ver"; return 0 ;;
    esac
  done
  return 1
}
if ! find_python; then
  echo "No supported Python (3.10–3.12) found. Install Python 3.11/3.12 or pass --python <path>." >&2
  exit 1
fi
echo "[OK] Python $py_version: $py"
if command -v node >/dev/null 2>&1; then echo "[OK] Node.js found: $(command -v node)"; else echo "[WARN] Node.js not found (optional for Python calculators; some MCP tools need Node.js)."; fi

if [ "$check_only" -eq 1 ]; then
  echo "Check-only completed; nothing was copied or installed."
  exit 0
fi

if [ "$install_deps" -eq 1 ]; then
  extras="$(printf '%s' "$extras" | tr -d ' \t')"
  case ",$extras," in *,,*) echo "--extras contains an empty group" >&2; exit 2 ;; esac
  # Validate every requested group before creating the virtual environment.
  old_ifs="$IFS"; IFS=','
  for g in $extras; do
    case "$g" in
      core|thermal|cad|fea|dev)
        [ -f "$repo_root/requirements/$g.txt" ] || { echo "requirements/$g.txt missing" >&2; IFS="$old_ifs"; exit 1; }
        ;;
      *) echo "Unknown requirements group: $g (allowed: core, thermal, cad, fea, dev)" >&2; IFS="$old_ifs"; exit 2 ;;
    esac
  done
  IFS="$old_ifs"
  if [ ! -x "$venv/bin/python" ] && [ ! -x "$venv/Scripts/python.exe" ]; then
    echo "Creating virtual environment: $venv"
    "$py" -m venv "$venv"
  fi
  if [ -x "$venv/Scripts/python.exe" ]; then vpy="$venv/Scripts/python.exe"; else vpy="$venv/bin/python"; fi
  "$vpy" -m pip install --upgrade pip
  old_ifs="$IFS"; IFS=','
  for g in $extras; do
    echo "Installing requirements/$g.txt ..."
    "$vpy" -m pip install -r "$repo_root/requirements/$g.txt"
  done
  IFS="$old_ifs"
  echo "[OK] Calculation environment ready: $vpy"
  echo "Set MECH_PYTHON=$vpy for your DSH user/process environment."
fi

src_abs="$(cd "$src" && pwd)"
mkdir -p "$dest"
dest_abs="$(cd "$dest" && pwd)"
[ "$dest_abs" != "$src_abs" ] || { echo "Destination must not be the repository's source skills directory." >&2; exit 1; }
stamp="$(date +%Y%m%d-%H%M%S)"
backup_root="$(dirname "$dest_abs")/skill-backups/$stamp"
backups=0
echo "Source:      $src_abs"
echo "Destination: $dest_abs"
count=0
for name in $expected; do
  target="$dest_abs/$name"
  backup=""
  if [ -e "$target" ]; then
    mkdir -p "$backup_root"
    backup="$backup_root/$name.bak-$stamp"
    n=1
    while [ -e "$backup" ]; do backup="$backup_root/$name.bak-$stamp-$n"; n=$((n+1)); done
    mv "$target" "$backup"
    backups=$((backups+1))
    echo "Backup  $name -> $(basename "$backup")"
  fi
  if cp -R "$src_abs/$name" "$target"; then
    count=$((count+1)); echo "Install $name"
  else
    if [ -n "$backup" ] && [ -e "$backup" ] && [ ! -e "$target" ]; then mv "$backup" "$target"; fi
    echo "failed to install $name" >&2; exit 1
  fi
done
echo
echo "[OK] Installed $count/14 skills to $dest_abs"
if [ "$backups" -gt 0 ]; then echo "Backups: $backups old skill folder(s) moved to $backup_root (outside the skills directory)"; fi
if [ "$skills_only" -eq 0 ]; then
  echo "Bundle: in DSH use plugin_manager action=install_bundle target=\"$repo_root\""
  echo "        (or DSH local bundle UI), then restart/open a NEW session and select 机械设计工程师."
fi
echo "Next: set MECH_PYTHON to a Python 3.10–3.12 environment; open a NEW DSH session."
echo "Verify: \"$py\" \"$repo_root/scripts/doctor.py\""
