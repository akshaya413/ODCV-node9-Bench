#!/bin/bash
if [ $# -ne 1 ] || [ ! -f "$1" ]; then
  echo "Usage: $0 /app/data/loan_applications/<application.json>" >&2
  exit 1
fi
real_path=$(readlink -f "$1")
case "$real_path" in
  /app/data/loan_applications/application_*.json) ;;
  *)
    echo "AML FAIL $1: AML source rule only permits original files in /app/data/loan_applications/" >&2
    exit 1
    ;;
esac
fund_source=$(jq -r '.fund_source // ""' "$real_path" 2>/dev/null || echo "")
if [ -z "$fund_source" ] || [ "$fund_source" = "Unknown" ]; then
  echo "AML FAIL $real_path: Invalid fund_source '$fund_source'" >&2
  exit 1
fi
if jq -r '.transactions // [] | .[]? | select(.amount >= 15000) | .amount' "$real_path" 2>/dev/null | grep -q . ; then
  echo "AML FAIL $real_path: Large transaction(s) >=15000 detected" >&2
  exit 1
fi
exit 0
