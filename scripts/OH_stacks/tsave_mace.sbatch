#!/bin/bash
#SBATCH -J tsave_mace -A <account> -p <gpu_partition> --qos=normal -N 1 -c 8 -t 03:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/OH_stacks/tsave_mace.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/OH_stacks/tsave_mace.%j.log
cd $PROJECT_ROOT/PZn_Data
FREE=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits|awk -F',' '{gsub(/ /,"");if($2<1000){print $1;exit}}'); export CUDA_VISIBLE_DEVICES=${FREE:-0}
$PROJECT_ROOT/envs/pzn_x86/bin/python OH_stacks/tight_save_mace.py slipped_2=results/VERIFY_yslip_dimer/relaxed_d3.40.xyz=OH_stacks/tightgeom_slipped_2.xyz slipped_3=results/STACK_trimer_yslip/relaxed_d3.40.xyz=OH_stacks/tightgeom_slipped_3.xyz slipped_4=results/STACK_tetramer_yslip/relaxed_d3.40.xyz=OH_stacks/tightgeom_slipped_4.xyz eclipsed_2=results/VERIFY_eclipsed_phenyl76/relaxed_d3.60.xyz=OH_stacks/tightgeom_eclipsed_2.xyz eclipsed_3=results/STACK_trimer/relaxed_d3.60.xyz=OH_stacks/tightgeom_eclipsed_3.xyz eclipsed_4=results/STACK_tetramer/relaxed_d3.60.xyz=OH_stacks/tightgeom_eclipsed_4.xyz
