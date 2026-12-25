#!/usr/bin/env bash

# Upgrade uv projects and apply security updates to pip and certifi.
#
# Examples of usage:
#   ./upgrade-uv-projects.sh       # Default depth: 2
#   ./upgrade-uv-projects.sh 3     # Maximum depth: 3
#
# For each matching uv.lock:
#   1. Run `uv sync --upgrade`.
#   2. Upgrade pip to >= 26.2.2 and certifi to >= 2026.10.19
#      in the project's virtual environment.
#   3. Verify the installed versions.
#
# Note: These security upgrades may change the installed environment
# without updating uv.lock. Review project constraints and lockfiles
# separately if you need reproducible versions.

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

    echo "---- Updating pip and certifi in $dir/.venv ----"

    if ! uv pip install \
        --python "$venv_python" \
        'pip>=26.2.2' \
        'certifi>=2026.10.19'; then
        echo "WARNING: Security package upgrade failed for $dir" >&2
        status=1
        continue
    fi

    echo "---- Verifying pip and certifi in $dir ----"

    if ! "$venv_python" -m pip --version; then
        echo "WARNING: Could not verify pip in $dir" >&2
        status=1
    fi

    if ! "$venv_python" -m pip show certifi; then
        echo "WARNING: Could not verify certifi in $dir" >&2
        status=1
    fi

done < <(find . -maxdepth "$MAXDEPTH" -type f -name 'uv.lock' -print0)

if [[ "$found" -eq 0 ]]; then
    echo "No uv.lock files found within depth $MAXDEPTH."
fi

exit "$status"
