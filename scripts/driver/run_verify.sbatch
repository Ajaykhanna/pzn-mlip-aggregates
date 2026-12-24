#!/bin/bash
#SBATCH -J pzn_verify
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_verify.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_verify.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "verify on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
T="5.0,4.5,4.0,3.8,3.6,3.4,3.2,3.0"
for seed in phenyl76 phenyl00; do
  $PY relax_driver.py --seed seeds/PZn_dimer_${seed}.xyz --nlayers 2 --mode eclipsed \
     --targets $T --out results/VERIFY_eclipsed_${seed} --device cuda --dtype float64 --fmax 0.03 --steps 500 \
     || echo "FAIL $seed"
done
echo "=== VERIFY compression (float64) ==="
for seed in phenyl76 phenyl00; do echo "## $seed"; grep "^\[eclipsed" results/VERIFY_eclipsed_${seed}/relax.log; done
echo done $(date)
