#!/bin/bash
#SBATCH -J ohpen_mace -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 06:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/pentamer_mace.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/pentamer_mace.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_x86/bin/python OH_stacks/oh_stack_relax.py \
  --model polar-1-l --dtype float32 --inp OH_stacks/OH_pentamer.xyz --out OH_stacks/OH_pentamer_mace_relaxed.xyz
