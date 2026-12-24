#!/bin/bash
#SBATCH -J pentuma -A <account> -p <gpu_partition> -N 1 -c 16 -t 01:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_pentuma.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_pentuma.%j.log
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_uma/bin/python $PROJECT_ROOT/PZn_Data/main_fig_binding/pent_tight_uma.py
