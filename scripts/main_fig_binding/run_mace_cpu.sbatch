#!/bin/bash
#SBATCH -J mbind_f64 -A <account> -p general -N 1 -c 32 -t 02:00:00
#SBATCH -o $PROJECT_ROOT/PZn_Data/main_fig_binding/logs2/job_mace_cpu.%j.log
#SBATCH -e $PROJECT_ROOT/PZn_Data/main_fig_binding/logs2/job_mace_cpu.%j.log
export OMP_NUM_THREADS=32
$PROJECT_ROOT/envs/pzn_x86/bin/python $PROJECT_ROOT/PZn_Data/main_fig_binding/mace_f64_cpu.py
