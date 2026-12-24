#!/bin/bash
#SBATCH -J pzn_torsion
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 8 -t 00:40:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_torsion.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_torsion.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "torsion penalty on GPU $CUDA_VISIBLE_DEVICES $(hostname) $(date)"
$PY torsion_penalty.py
echo done $(date)
