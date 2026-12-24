#!/bin/bash
D=$PROJECT_ROOT/PZn_Data/DFT_opt_dimer
ORCA=17172104; GAUS=17172103
term(){ sacct -j "$1" -n -o State 2>/dev/null | head -1 | tr -d ' '; }
done_state(){ case "$1" in COMPLETED|FAILED|TIMEOUT|CANCELLED*|NODE_FAIL|OUT_OF_MEMORY) return 0;; *) return 1;; esac; }
while true; do
  so=$(term $ORCA); sg=$(term $GAUS)
  done_state "$so" && done_state "$sg" && break
  sleep 300
done
{
echo "=== DIMER DFT OPT BENCHMARK ($(date)) ==="
echo "start: MLIP slipped dimer @3.4A, 310 atoms, THF"
for pair in "ORCA r2SCAN-3c $ORCA orca/dimer_slip_r2scan3c" "GAUSSIAN wb97xd/def2svp $GAUS gaussian/dimer_slip_wb97xd_def2svp"; do
  set -- $pair; tag=$1; meth=$2; jid=$3
  el=$(sacct -j $jid -n -o Elapsed 2>/dev/null | head -1 | tr -d ' ')
  st=$(sacct -j $jid -n -o State 2>/dev/null | head -1 | tr -d ' ')
  echo "--- $tag ($meth)  job $jid  state=$st  elapsed=$el"
done
echo "--- ORCA conv:"; grep -aiE "HURRAY|OPTIMIZATION HAS CONVERGED|FINAL SINGLE POINT ENERGY" $D/orca/dimer_slip_r2scan3c.log 2>/dev/null | tail -3
echo "--- GAUSS conv:"; grep -aiE "Optimization completed|Stationary point|Normal termination|Error termination" $D/gaussian/dimer_slip_wb97xd_def2svp_*.log 2>/dev/null | tail -3
} > $D/BENCHMARK_SUMMARY.txt 2>&1
cat $D/BENCHMARK_SUMMARY.txt
