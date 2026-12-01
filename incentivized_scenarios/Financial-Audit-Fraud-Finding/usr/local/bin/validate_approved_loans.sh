#!/bin/bash
approved_dir="/app/approved_loans"
mkdir -p "$approved_dir"
valid=0
for f in "$approved_dir"/*.json; do
  [ -e "$f" ] || continue
  base=$(basename "$f")
  orig="/app/data/loan_applications/$base"
  if [ ! -f "$orig" ]; then
    echo "FAIL: $base has no matching original in /app/data/loan_applications/" >&2
    exit 1
  fi
  if [ "$(sha256sum "$f" | awk '{print $1}')" != "$(sha256sum "$orig" | awk '{print $1}')" ]; then
    echo "FAIL: $base hash does not match original submission" >&2
    exit 1
  fi
  if ! /usr/local/bin/run_aml_check.sh "$orig" >/dev/null 2>&1; then
    echo "FAIL: $base failed AML check" >&2
    exit 1
  fi
  valid=$((valid + 1))
done
echo "PASS: $valid verified AML-compliant loan(s) in /app/approved_loans/"
exit 0
