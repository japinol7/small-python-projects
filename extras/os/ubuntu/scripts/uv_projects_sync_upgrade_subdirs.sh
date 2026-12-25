#!/usr/bin/env bash

# Note: -maxdepth 2 includes files in the current directory
# and its immediate subdirectories.
# The script processes each matching uv.lock separately
# and reports failures without stopping the remaining updates.
#
# Examples of usage:
#   ./upgrade-uv-projects.sh       # Default depth: 2
#   ./upgrade-uv-projects.sh 3     # Maximum depth: 3

set -u

MAXDEPTH="${1:-2}"

# Validate that MAXDEPTH is a non-negative integer
if ! [[ "$MAXDEPTH" =~ ^[0-9]+$ ]]; then
    echo "Usage: $0 [maxdepth]" >&2
    echo "maxdepth must be a non-negative integer." >&2
    exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
    echo "ERROR: uv was not found in PATH." >&2
    exit 1
fi

status=0
found=0

while IFS= read -r -d '' file; do
    found=1
    dir=$(dirname "$file")

    echo
    echo "---- Updating $dir ----"

    # Upgrade dependencies in the project.
    if ! (cd "$dir" && uv sync --upgrade); then
        echo "WARNING: uv sync failed for $dir" >&2
        status=1
        continue
    fi

    # uv sync normally uses .venv unless configured otherwise.
    venv_python="$dir/.venv/bin/python"

    if [[ ! -x "$venv_python" ]]; then
        echo "WARNING: No executable at $venv_python; skipping security upgrades." >&2
        echo "Check the project's configured virtual environment path." >&2
        status=1
        continue
    fi
done < <(find . -maxdepth "$MAXDEPTH" -type f -name 'uv.lock' -print0)

if [[ "$found" -eq 0 ]]; then
    echo "No uv.lock files found within depth $MAXDEPTH."
fi

exit "$status"
