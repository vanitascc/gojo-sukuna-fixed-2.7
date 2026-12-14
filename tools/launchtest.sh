#!/bin/bash
# usage: launchtest.sh <packageDir> <label>
ME3="${ME3:-me3}"   # path to me3.exe
PKG="$(cygpath -w "$1")"
before=$(tasklist //FI "IMAGENAME eq eldenring.exe" //NH | grep -c eldenring)
[ "$before" -gt 0 ] && { echo "eldenring already running, aborting"; exit 1; }
"$ME3" launch -g eldenring --package "$PKG" --savefile ER0000_gojo_test.sl2 > /dev/null 2>&1 &
pid=""
for i in $(seq 1 60); do sleep 1; pid=$(tasklist //FI "IMAGENAME eq eldenring.exe" //NH //FO CSV | grep eldenring | cut -d, -f2 | tr -d '"'); [ -n "$pid" ] && break; done
[ -z "$pid" ] && { echo "$2: game never started"; exit 2; }
for i in $(seq 1 75); do sleep 1; tasklist //FI "PID eq $pid" //NH | grep -q eldenring || { echo "$2: CRASHED after ${i}s"; exit 3; }; done
echo "$2: still running after 75s (OK)"; taskkill //PID $pid //F > /dev/null
