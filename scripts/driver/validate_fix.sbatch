#!/bin/bash
#SBATCH -J pzn_val
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=debug
#SBATCH -N 1
#SBATCH -c 8
#SBATCH -t 00:30:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/validate_fix.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/validate_fix.%j.log
set -x
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F, '{gsub(/ /,"");if($2<2000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
echo "VALIDATE fix on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
# eclipsed (no slip) vs scan (slip allowed), phenyl76 seed, float32, few steps
$PY relax_driver.py --seed seeds/PZn_dimer_phenyl76.xyz --nlayers 2 --mode eclipsed \
   --targets 5.0,4.0,3.4 --out results/VAL_eclipsed --device cuda --dtype float32 --fmax 0.08 --steps 120
$PY relax_driver.py --seed seeds/PZn_dimer_phenyl76.xyz --nlayers 2 --mode scan \
   --targets 5.0,4.0,3.4 --out results/VAL_scan --device cuda --dtype float32 --fmax 0.08 --steps 120
echo "=== VALIDATION RESULTS ==="
echo "-- eclipsed (no slip) --"; grep "^\[eclipsed" results/VAL_eclipsed/relax.log
echo "-- scan (slip allowed) --"; grep "^\[scan" results/VAL_scan/relax.log
echo "done $(date)"
