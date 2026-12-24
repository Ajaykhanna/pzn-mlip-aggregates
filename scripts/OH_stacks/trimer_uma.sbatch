#!/bin/bash
#SBATCH -J ohtri_uma -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 06:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/trimer_uma.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/trimer_uma.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_uma/bin/python OH_stacks/oh_stack_relax.py \
  --model uma-s-1p2 --dtype float64 --inp OH_stacks/OH_trimer.xyz --out OH_stacks/OH_trimer_uma_relaxed.xyz
