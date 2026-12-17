#!/usr/bin/env bash
# Copy bundled DSH/Agent Skills into ~/.dsh/skills.
# Existing skill directories are backed up as <name>.bak-<timestamp>.
# Usage: bash scripts/install-skills.sh [destination]
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_dir="$(cd "$script_dir/../skills" && pwd)"
dest_root="${1:-$HOME/.dsh/skills}"
stamp="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$dest_root"
echo "Source:      $source_dir"
echo "Destination: $dest_root"

count=0
shopt -s nullglob
for src in "$source_dir"/*/; do
  src="${src%/}"
  name="$(basename "$src")"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "Skipped $name: SKILL.md not found" >&2
    continue
  fi
  target="$dest_root/$name"
  if [ -e "$target" ]; then
    backup="$dest_root/$name.bak-$stamp"
    echo "Backup existing $name -> $(basename "$backup")"
    mv "$target" "$backup"
  fi
  cp -R "$src" "$target"
  echo "Installed $name"
  count=$((count + 1))
done

echo
 echo "Done. Installed $count skill(s)."
echo "Open a new DeepSeek Harness session so the skill catalog is rescanned."
