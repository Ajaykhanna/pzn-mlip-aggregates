#!/bin/bash
#SBATCH -J pzn_xslip
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 12 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_xslip.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_xslip.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "xslip on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
$PY slipmap.py --seed seeds/PZn_dimer_phenyl76.xyz --d 3.4 --sx 4,5,6,7,8 --sy 0,1,2 \
   --out results/xslip_ext_d3.4 --dtype float32 --fmax 0.05 --steps 300
echo "=== extended x-slip ==="; grep -E "^#|t=" results/xslip_ext_d3.4/slipmap.log
echo done $(date)
