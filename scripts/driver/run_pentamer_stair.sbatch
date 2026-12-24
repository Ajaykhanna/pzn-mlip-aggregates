#!/bin/bash
#SBATCH -J penta_stair
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_pentamer_stair.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_pentamer_stair.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "pentamer staircase on GPU $CUDA_VISIBLE_DEVICES $(hostname) $(date)"
$PY staircase_scan.py --nlayers 5 --d 3.4 --sx 0,2,3,4,5,6 --out results/STAIR_pentamer_d3.4 --model polar-1-l --dtype float32 --fmax 0.05 --steps 350
echo "=== pentamer staircase summary (dE/interface vs sx=0) ==="; grep -A9 "# summary\|# MIN" results/STAIR_pentamer_d3.4/staircase.log
echo done $(date)
