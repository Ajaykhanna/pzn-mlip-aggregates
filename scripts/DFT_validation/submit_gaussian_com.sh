#!/bin/bash
#SBATCH --job-name=g16_pzn
#SBATCH --partition=<cpu_partition>
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=220G
#SBATCH --time=48:00:00
#SBATCH --qos=long
#SBATCH --output=$PROJECT_ROOT/PZn_Data/DFT_validation/%x_%j.out
#SBATCH --error=$PROJECT_ROOT/PZn_Data/DFT_validation/%x_%j.err
INPUT="$1"
export g16root=$G16ROOT
source $g16root/g16/bsd/g16.profile
export PATH=$g16root/g16:$PATH
ulimit -s unlimited
ulimit -l unlimited 2>/dev/null
export GAUSS_SCRDIR=/tmp/g16_${SLURM_JOB_ID}
mkdir -p "$GAUSS_SCRDIR"; trap 'rm -rf "$GAUSS_SCRDIR"' EXIT
echo "Node: $(hostname)  Cores: $SLURM_CPUS_PER_TASK  Scratch: $GAUSS_SCRDIR  Input: $INPUT  Start: $(date)"
cd "$(dirname "$INPUT")"
g16 < "$INPUT" > "${INPUT%.com}_${SLURM_JOB_ID}.log" 2>&1
echo "Exit: $?  End: $(date)"
