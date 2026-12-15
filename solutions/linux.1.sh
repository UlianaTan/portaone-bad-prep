#!/usr/bin/env bash
set -euo pipefail
awk '$2 == "ERROR" {print $3, $4}' "$1"
