#!/bin/bash
#SBATCH -J tsp_uma -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 01:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/tsp_uma.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/tsp_uma.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/PZn_Data/../envs/pzn_uma/bin/python OH_stacks/tight_sp_uma.py slipped_2=OH_stacks/tightgeom_slipped_2.xyz slipped_3=OH_stacks/tightgeom_slipped_3.xyz slipped_4=OH_stacks/tightgeom_slipped_4.xyz eclipsed_2=OH_stacks/tightgeom_eclipsed_2.xyz eclipsed_3=OH_stacks/tightgeom_eclipsed_3.xyz eclipsed_4=OH_stacks/tightgeom_eclipsed_4.xyz
