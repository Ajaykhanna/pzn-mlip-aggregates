#!/bin/bash
#SBATCH -J uma_complete
#SBATCH -A <account>
#SBATCH -p <gpu_partition>
#SBATCH --qos=normal
#SBATCH -N 1 -c 16 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/run_uma_complete.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/run_uma_complete.%j.log
set -x; export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$PROJECT_ROOT/envs/pzn_uma/bin/python
cd $PROJECT_ROOT/PZn_Data
G=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F, '{gsub(/ /,"");if($2<2000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${G:-0}
T="5.0,4.5,4.0,3.6,3.4,3.2"
# eclipsed: trimer/tetramer/pentamer
$PY relax_driver.py --seed seeds/PZn_trimer_eclipsed_exp.xyz   --nlayers 3 --mode eclipsed --targets $T --out results/UMA_trimer_eclipsed   --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-tri-ecl
$PY relax_driver.py --seed seeds/PZn_tetramer_eclipsed_exp.xyz --nlayers 4 --mode eclipsed --targets $T --out results/UMA_tetramer_eclipsed --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-tet-ecl
$PY relax_driver.py --seed seeds/PZn_pentamer_eclipsed_exp.xyz --nlayers 5 --mode eclipsed --targets $T --out results/UMA_pentamer_eclipsed --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-pen-ecl
# slip: dimer/tetramer/pentamer (trimer-slip already done)
$PY relax_driver.py --seed seeds/PZn_dimer_yslip15.xyz    --nlayers 2 --mode eclipsed --targets $T --out results/UMA_dimer_yslip    --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-dim-ysl
$PY relax_driver.py --seed seeds/PZn_tetramer_yslip15.xyz --nlayers 4 --mode eclipsed --targets $T --out results/UMA_tetramer_yslip --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-tet-ysl
$PY relax_driver.py --seed seeds/PZn_pentamer_yslip15.xyz --nlayers 5 --mode eclipsed --targets $T --out results/UMA_pentamer_yslip --device cuda --model uma-s-1p2 --fmax 0.05 --steps 400 --notraj || echo FAIL uma-pen-ysl
echo "=== UMA complete done $(date) ==="
for d in UMA_trimer_eclipsed UMA_tetramer_eclipsed UMA_pentamer_eclipsed UMA_dimer_yslip UMA_tetramer_yslip UMA_pentamer_yslip; do echo "## $d"; grep -c "^\[eclipsed" results/$d/relax.log; done
