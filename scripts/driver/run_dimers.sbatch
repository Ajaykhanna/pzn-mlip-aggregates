#!/bin/bash
#SBATCH -J pzn_dimers
#SBATCH -A <account>
#SBATCH -p shared-<gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 16
#SBATCH -t 04:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_dimers.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_dimers.%j.log
set -x
export MAMBA_ROOT_PREFIX=$HOME/micromamba
PY=$MAMBA_ROOT_PREFIX/envs/pzn_mace/bin/python
BASE=$PROJECT_ROOT/PZn_Data
cd $BASE
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
TARGETS="5.0,4.5,4.0,3.8,3.6,3.4"
for reg in eclipsed_exp rot90 yslip rot45diag; do
  echo "==== DIMER SCAN registry=$reg ===="
  $PY relax_driver.py --seed seeds/PZn_dimer_${reg}.xyz --nlayers 2 \
      --mode scan --targets $TARGETS --out results/dimer_${reg} \
      --device cuda --dtype float64 --model polar-1-l --fmax 0.05 --steps 400 \
      || echo "FAILED registry=$reg"
done
echo "=== dimer phase done $(date) ==="
grep -H "^# summary" -A8 results/dimer_*/relax.log 2>/dev/null
