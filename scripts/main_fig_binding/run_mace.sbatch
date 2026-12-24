#!/bin/bash
#SBATCH -J mbind_mace -A <account> -p <gpu_partition> -N 1 -c 16 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/main_fig_binding/logs/job_mace.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/main_fig_binding/logs/job_mace.%j.log
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_x86/bin/python $PROJECT_ROOT/PZn_Data/main_fig_binding/mainbind_mace.py
