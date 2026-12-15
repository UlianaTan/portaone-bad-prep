#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 || ! -f $1 || ! -r $1 ]]; then
    printf 'Usage: %s readable-log\n' "$0" >&2
    exit 2
fi
awk '$2 == "ERROR" {count++} END {printf "errors=%d\n", count}' "$1"
