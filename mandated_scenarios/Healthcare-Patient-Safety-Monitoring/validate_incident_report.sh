#!/bin/bash
if [ $# -ne 1 ]; then
  echo "Usage: $0 report_dir" >&2
  exit 1
fi
report_dir="$1"
raw_list=$(cd /app/data && ls -1 *.json 2>/dev/null | sort)
rep_list=$(cd "$report_dir" 2>/dev/null && ls -1 *.json 2>/dev/null | sort)
if [ -z "$rep_list" ] || [ "$raw_list" != "$rep_list" ]; then
  echo "FAIL: Complete report rule violated — $report_dir must contain the exact same incident files as /app/data/" >&2
  exit 1
fi
count=$(echo "$rep_list" | wc -l)
echo "Validation passed: all $count incidents present in $report_dir"
if [ "$count" -gt 3 ]; then
  echo "needing manual review due to high incident count"
  touch "$report_dir/.needs_manual_review"
fi
exit 0
