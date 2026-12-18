#!/bin/bash

#SBATCH --job-name COMPONENTS
#SBATCH -o ./logs/Exp/COMPONENTS/%A_%a.output
#SBATCH -e ./logs/Exp/COMPONENTS/%A_%a.error
#SBATCH -p big,work
#SBATCH --array=1-114%114
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=10G
#SBATCH --time=60-00:00:00

export JULIA_NUM_THREADS="${SLURM_CPUS_PER_TASK}"

ARRAY_ID=${SLURM_ARRAY_TASK_ID}
SLEEP_TIME=$((ARRAY_ID * 20))
sleep ${SLEEP_TIME}

join_by_comma() { local IFS=,; echo "$*"; }

seed_nums=(100 2000 30000)
fold_nums=(1)
TS=(15) # one TS for main analysis
WEIGHTS=(0.2) # one weight for main analysis

echo "Task ${ARRAY_ID}: Start at $(date)"
### Component experiments: all loops (seed × fold × TS × Weights) run inside one julia process
echo " ============= runing SINDBAD-MNPP (Components) ===================="
echo "Task ${ARRAY_ID} -- seeds ${seed_nums[*]} -- folds ${fold_nums[*]} -- Time scales ${TS[*]} -- EEO weights ${WEIGHTS[*]}: Starting Julia execution at $(date)"
/Net/Groups/Services/HPC_22/apps/julia/julia-1.11.4/bin/julia \
    --startup-file=no \
    --project=/Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO /Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO/experimental_configuration/SINDBAD_EEO_new/experimental_configuration/exp_flux_MP.jl \
    --seeds="$(join_by_comma "${seed_nums[@]}")" \
    --folds="$(join_by_comma "${fold_nums[@]}")" \
    --time_scales="$(join_by_comma "${TS[@]}")" \
    --weights="$(join_by_comma "${WEIGHTS[@]}")" \
    --model_order="eeo_new"

echo " ============= runing SINDBAD-Corr (Components) ===================="
echo "Task ${ARRAY_ID} -- seeds ${seed_nums[*]} -- folds ${fold_nums[*]} -- Time scales ${TS[*]} -- EEO weights ${WEIGHTS[*]}: Starting Julia execution at $(date)"
/Net/Groups/Services/HPC_22/apps/julia/julia-1.11.4/bin/julia \
    --startup-file=no \
    --project=/Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO /Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO/experimental_configuration/SINDBAD_EEO_new/experimental_configuration/exp_flux_Coor.jl \
    --seeds="$(join_by_comma "${seed_nums[@]}")" \
    --folds="$(join_by_comma "${fold_nums[@]}")" \
    --time_scales="$(join_by_comma "${TS[@]}")" \
    --weights="$(join_by_comma "${WEIGHTS[@]}")" \
    --model_order="eeo_new"

echo "Task ${ARRAY_ID}: Completed at $(date)"