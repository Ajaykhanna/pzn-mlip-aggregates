#!/bin/bash
#SBATCH -J pentf64 -A <account> -p general -N 1 -c 32 -t 01:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_spf64.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_spf64.%j.log
export OMP_NUM_THREADS=32
$PROJECT_ROOT/envs/pzn_x86/bin/python $PROJECT_ROOT/PZn_Data/main_fig_binding/pent_sp_f64.py
