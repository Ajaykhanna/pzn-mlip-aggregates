#!/bin/bash
#SBATCH -J pzn_stacks
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 04:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_stacks.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_stacks.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_x86/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
echo "stacks on GPU $CUDA_VISIBLE_DEVICES $(hostname)"
T="5.0,4.5,4.0,3.6,3.4,3.2"
$PY relax_driver.py --seed seeds/PZn_trimer_eclipsed_exp.xyz   --nlayers 3 --mode eclipsed --targets $T --out results/STACK_trimer   --device cuda --dtype float32 --fmax 0.05 --steps 400 || echo FAIL trimer
$PY relax_driver.py --seed seeds/PZn_tetramer_eclipsed_exp.xyz --nlayers 4 --mode eclipsed --targets $T --out results/STACK_tetramer --device cuda --dtype float32 --fmax 0.05 --steps 400 || echo FAIL tetramer
$PY relax_driver.py --seed seeds/PZn_pentamer_eclipsed_exp.xyz --nlayers 5 --mode eclipsed --targets $T --out results/STACK_pentamer --device cuda --dtype float32 --fmax 0.05 --steps 400 || echo FAIL pentamer
echo "=== STACK per-interface results ==="
for s in trimer tetramer pentamer; do echo "## $s"; grep "^\[eclipsed" results/STACK_$s/relax.log; done
echo done $(date)
