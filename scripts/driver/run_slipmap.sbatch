#!/bin/bash
#SBATCH -J pzn_slipmap
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_slipmap.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_slipmap.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/PZn_Data/../envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "slipmap on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
for d in 3.4 3.6; do
  $PY slipmap.py --seed seeds/PZn_dimer_phenyl76.xyz --d $d --sx 0,1,2,3,4 --sy 0,1,2,3,4 \
     --out results/slipmap_d${d} --dtype float32 --fmax 0.05 --steps 250 || echo "FAIL slipmap $d"
done
echo "=== SLIP MAPS ==="; for d in 3.4 3.6; do echo "## d=$d"; grep -E "^#|^ *[0-9]" results/slipmap_d${d}/slipmap.log | tail -20; done
echo done $(date)
