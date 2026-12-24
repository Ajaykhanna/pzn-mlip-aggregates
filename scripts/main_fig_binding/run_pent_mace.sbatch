#!/bin/bash
#SBATCH -J pent_f64 -A <account> -p general -N 1 -c 36 -t 04:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_pent.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/main_fig_binding/logs_tight/job_pent.%j.log
export OMP_NUM_THREADS=36
$PROJECT_ROOT/envs/pzn_x86/bin/python $PROJECT_ROOT/PZn_Data/main_fig_binding/pent_tight_mace.py
