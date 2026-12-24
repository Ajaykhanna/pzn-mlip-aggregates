#!/bin/bash
#SBATCH -J tb_slipped_mace -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/tight_slipped_mace.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/tight_slipped_mace.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_x86/bin/python OH_stacks/tight_relax.py polar-1-l float64 2=results/VERIFY_yslip_dimer/relaxed_d3.40.xyz 3=results/STACK_trimer_yslip/relaxed_d3.40.xyz 4=results/STACK_tetramer_yslip/relaxed_d3.40.xyz
