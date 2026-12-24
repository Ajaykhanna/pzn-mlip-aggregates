#!/bin/bash
#SBATCH -J oh_xtb -A <account> -p general --qos=normal -N 1 -c 16 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_test/run_xtb.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_test/run_xtb.%j.log
source $CONDA_ROOT/etc/profile.d/conda.sh
conda activate xtb_env
cd $PROJECT_ROOT/PZn_Data/OH_test
export OMP_NUM_THREADS=16
cp ../COLLAB_DELIVERY/OH_Dimer_Slipped.xyz oh_in.xyz
xtb oh_in.xyz --opt --gfn 2 --alpb thf --input xtb_fix.inp --chrg 0 --uhf 0 > xtb_opt.out 2>&1
cp xtbopt.xyz OH_dimer_xtb_relaxed.xyz
echo "XTB DONE $(date)"
