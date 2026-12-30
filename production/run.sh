#!/usr/bin/env bash
set -eu
scripts=$(cd "$(dirname "$0")" && pwd)
source "${ROOT:-$(dirname "$scripts")}/pilot/env.sh"
export ROOT
mkdir -p production/takes logs
for item in "$@";do
 label=${item%%:*}; take=${item##*:}
 echo "$(date -u +%T)  Start $take"
 if python -IBu "$scripts/capture.py" "$label" "$take" >"logs/$take.txt" 2>&1; then echo "$take passed"; else echo "$take failed"; fi
 tail -4 "logs/$take.txt"
done
