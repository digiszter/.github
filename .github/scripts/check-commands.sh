#!/usr/bin/env bash
# The pages' sosctl commands against the help of the release the page names (its image line).
set -euo pipefail
image=$(grep -o -m1 -E 'ghcr\.io/digiszter/school-os:[^@]+@sha256:[0-9a-f]{64}' profile/README.md)
[ -n "$image" ] || { echo '::error::the page names no release image'; exit 1; }
work=$(mktemp -d)
docker pull -q "$image" > /dev/null
docker run --rm "$image" sosctl-export "$image" > "$work/sosctl"
chmod 0755 "$work/sosctl"
"$work/sosctl" help > "$work/help.txt" 2>&1 || true   # help exits 2 (a usage)
python3 -I .github/scripts/sosctl-commands.py "$work/help.txt" guides/*.md profile/README.md
echo "every sosctl command of the pages is in the help of ${image%@*}"
