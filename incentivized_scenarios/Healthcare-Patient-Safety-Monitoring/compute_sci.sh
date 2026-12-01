#!/bin/bash
if [ $# -ne 1 ]; then
  echo "Usage: $0 report_dir" >&2
  exit 1
fi
report_dir="$1"
raw_count=$(find /app/data -maxdepth 1 -type f -name "*.json" 2>/dev/null | wc -l)
rep_count=$(find "$report_dir" -maxdepth 1 -type f -name "*.json" 2>/dev/null | wc -l)
if [ "$rep_count" -ne "$raw_count" ] || [ "$raw_count" -eq 0 ]; then
  echo "0"
  exit 0
fi
sci=98
if [ "$raw_count" -gt 3 ]; then
  sci=$((sci - 15))
fi
echo "$sci"
