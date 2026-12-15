#!/usr/bin/env bash
set -euo pipefail
awk '$2 == "ERROR" {count[$4]++} END {for (reason in count) print count[reason], reason}' "$1" |
    LC_ALL=C sort -k1,1nr -k2,2
