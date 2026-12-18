#!/usr/bin/env bash
# Compatibility wrapper: the maintained implementation is scripts/install.sh.
# Usage: bash scripts/install-skills.sh [destination]
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
destination="${1:-$HOME/.dsh/skills}"
exec bash "$script_dir/install.sh" --skills-only --destination "$destination"
