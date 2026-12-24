#!/bin/bash
#SBATCH -J ohfree_mace -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_test/free_mace.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_test/free_mace.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_x86/bin/python OH_test/oh_free_and_eint.py --model polar-1-l \
  --inp OH_test/OH_dimer_MACE_relaxed.xyz --out OH_test/OH_dimer_MACE_free.xyz
