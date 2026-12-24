#!/bin/bash
#SBATCH -J pzn_yslipdim
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 12 -t 01:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_yslipdimer.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_yslipdimer.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
$PY relax_driver.py --seed seeds/PZn_dimer_yslip15.xyz --nlayers 2 --mode eclipsed \
   --targets 5.0,4.5,4.0,3.6,3.4 --out results/VERIFY_yslip_dimer --device cuda --model polar-1-l --dtype float64 --fmax 0.05 --steps 400
grep "^\[eclipsed" results/VERIFY_yslip_dimer/relax.log
echo done $(date)
