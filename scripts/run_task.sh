#!/bin/bash
# Sample script that echoes parameters passed via placeholders

echo "Starting task on $(hostname)"
echo "Parameter 1: __PARAM1__"
echo "Parameter 2: __PARAM2__"

# Simulate possible failure if PARAM1 equals 'fail'
if [ "__PARAM1__" = "fail" ]; then
  echo "Simulated failure triggered" >&2
  exit 2
fi

echo "Task completed successfully"
exit 0
