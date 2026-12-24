#!/bin/bash
#SBATCH -J tb_eclipsed_uma -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/tight_eclipsed_uma.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/tight_eclipsed_uma.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_uma/bin/python OH_stacks/tight_relax.py uma-s-1p2 float64 2=results/UMA_dimer_eclipsed/relaxed_d3.60.xyz 3=results/UMA_trimer_eclipsed/relaxed_d3.60.xyz 4=results/UMA_tetramer_eclipsed/relaxed_d3.60.xyz
