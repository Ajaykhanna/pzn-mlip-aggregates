#!/bin/bash
#SBATCH -J pzn_phenyl
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1
#SBATCH -c 16
#SBATCH -t 04:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_phenyl.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_phenyl.%j.log
set -x
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
FREE_GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | awk -F, '{gsub(/ /,"");if($2<2000){print $1; exit}}')
export CUDA_VISIBLE_DEVICES=${FREE_GPU:-0}
echo "eclipsed phenyl compression on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
TARGETS="5.0,4.5,4.0,3.8,3.6,3.4"
# Eclipsed (aligned, H-preserving) compression; phenyls start at 76/45/20/0 deg and relax freely.
for t in 76 45 20 00; do
  echo "==== ECLIPSED phenyl-start=${t}deg ===="
  $PY relax_driver.py --seed seeds/PZn_dimer_phenyl${t}.xyz --nlayers 2 \
     --mode eclipsed --targets $TARGETS --out results/eclipsed_phenyl${t} \
     --device cuda --dtype float64 --model polar-1-l --fmax 0.05 --steps 400 \
     || echo "FAILED phenyl${t}"
done
echo "=== phenyl eclipsed runs done $(date) ==="
for t in 76 45 20 00; do echo "## phenyl${t}"; grep "^\[scan" results/eclipsed_phenyl${t}/relax.log 2>/dev/null; done
