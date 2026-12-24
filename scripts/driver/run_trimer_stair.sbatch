#!/bin/bash
#SBATCH -J tri_stair
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_trimer_stair.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_trimer_stair.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "trimer stair+free on GPU $CUDA_VISIBLE_DEVICES $(hostname) $(date)"

echo "===== #1: uniform x-staircase scan, trimer @3.4 A ====="
$PY staircase_scan.py --nlayers 3 --d 3.4 --sx 0,1,2,3,4,5,6 --out results/STAIR_trimer_d3.4 --model polar-1-l --dtype float32 --fmax 0.05 --steps 350

echo "===== #2: FREE-registry relaxation @3.4 A (fix Zn z only, xy free) from H-registry ====="
$PY relax_driver.py --seed results/STACK_trimer_yslip/relaxed_d3.40.xyz --nlayers 3 --mode scan --targets 3.4 \
   --out results/FREE_trimer_yslip --device cuda --model polar-1-l --dtype float32 --fmax 0.05 --steps 400
# also free-relax starting from a mildly x-perturbed (sx=1.5) staircase to probe the basin boundary
$PY relax_driver.py --seed results/STAIR_trimer_d3.4/stair_sx1.5.xyz --nlayers 3 --mode scan --targets 3.4 \
   --out results/FREE_trimer_fromSx1.5 --device cuda --model polar-1-l --dtype float32 --fmax 0.05 --steps 400 || echo "(sx1.5 start skipped)"
echo "=== #1 staircase summary ==="; grep -A10 "# summary" results/STAIR_trimer_d3.4/staircase.log
echo "=== #2 free-relax results ==="; for d in FREE_trimer_yslip FREE_trimer_fromSx1.5; do echo "## $d"; grep "^\[scan" results/$d/relax.log 2>/dev/null; done
echo done $(date)
