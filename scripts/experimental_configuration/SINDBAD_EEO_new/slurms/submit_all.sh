#!/bin/bash

#SBATCH --job-name submit_chain
#SBATCH -o ./logs/Exp/submit_chain/submit_chain_%j.output
#SBATCH -e ./logs/Exp/submit_chain/submit_chain_%j.error
#SBATCH -p big,work
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=60-00:00:00

# Submit the four experiment scripts as PER-TASK chains ("lanes"):
#   lane i:  main[i] -> COMPONENTS[i] -> SUP_TS[i] -> SUP_WEIGHT[i]
# Stage k+1 of task i starts as soon as stage k of the SAME task i has finished,
# independent of how far the other tasks are. So a fast site moves on to the
# next experiment immediately instead of waiting for the slowest site.
#
# Implementation: every stage is submitted ONCE as an array job over all tasks
# (so each stage has a single array job id, e.g. 8411083_[1-114]); stage k+1 uses
#   --dependency=aftercorr:<array job id of stage k>
# i.e. task i of stage k+1 waits only for task i of stage k.
# RUN_TAG: every later stage gets RUN_TAG=<array job id of stage 1> via --export,
# and exp_flux*.jl uses it as folder_seed, so all stages of one submission write
# to folders with the SAME id (stage 1 falls back to its own SLURM_ARRAY_JOB_ID,
# which is the same number).
# To reuse an EXISTING id (e.g. main already finished as array job 8404836 and
# only the later stages are re-submitted), set RUN_TAG yourself:
#   RUN_TAG=8404836 bash slurms/submit_all.sh {1..114}
# then all stages, including the first submitted one, use that id.
# This script only submits and exits (takes a few seconds); it can be run with
# `bash slurms/submit_all.sh [task ids...]` or `sbatch slurms/submit_all.sh [task ids...]`.
#
# Dependency semantics: aftercorr requires task i of the previous stage to end
# with state COMPLETED. The slurm_*.sh scripts end with `echo`, so they exit 0
# even if julia fails -> the next stage still runs (like afterany). Only if a
# task is killed (TIMEOUT / OUT_OF_MEMORY / CANCELLED / NODE_FAIL) the later
# stages of THAT task are cancelled automatically (--kill-on-invalid-dep=yes)
# instead of staying pending forever.

set -euo pipefail

# Array task IDs (sites) to run; overrides the --array line in the scripts.
# Any list works, brace ranges included, e.g.
#   TASKS=({1..114})            all sites
#   TASKS=(3 17 42)             selected sites
#   TASKS=({1..10} 25 {90..95}) mixed

# A range
# sbatch slurms/submit_all.sh {1..50}

# Selected sites
# sbatch slurms/submit_all.sh 3 17 42

# Mixed
# sbatch slurms/submit_all.sh {1..10} 25 {90..95}

# Step of 2 (odd-numbered sites)
# sbatch slurms/submit_all.sh {1..114..2}

TASKS=({1..114})
if [[ $# -gt 0 ]]; then
    TASKS=("$@")
fi
for i in "${TASKS[@]}"; do
    [[ "$i" =~ ^[0-9]+$ ]] || { echo "Invalid task id: '$i'" >&2; exit 1; }
done
# drop duplicates, sort numerically
mapfile -t TASKS < <(printf "%s\n" "${TASKS[@]}" | sort -n -u)

# Order of execution (edit to reorder / drop experiments)
JOBS=(
    slurm_main_exp.sh
    slurm_SUP_Effects_Weight.sh
    # slurm_EEO_Components.sh
    # slurm_SUP_Effects_Timescale.sh
)

# Absolute path: when run via sbatch, BASH_SOURCE points to Slurm's spool copy
SLURM_DIR="/Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO/experimental_configuration/SINDBAD_EEO_new/slurms"
# The #SBATCH -o/-e paths are "./logs/...", relative to the submit directory,
# which is the parent of slurms/ (SINDBAD_EEO_new/)
SUBMIT_DIR="$(dirname "${SLURM_DIR}")"
cd "${SUBMIT_DIR}"

# When this script itself runs as a Slurm job, drop the wrapper job's
# SLURM_*/SBATCH_* variables so they cannot leak into the child jobs
# (each child job uses only its own #SBATCH settings). SLURM_CONF is kept.
if [[ -n "${SLURM_JOB_ID:-}" ]]; then
    for v in $(compgen -e | grep -E '^(SLURM_|SBATCH_)' | grep -v '^SLURM_CONF$'); do
        unset "$v"
    done
fi

mkdir -p logs/Exp/main logs/Exp/COMPONENTS logs/Exp/SUP_TS_EFFECTS logs/Exp/SUP_WEIGHT_EFFECTS logs/Exp/submit_chain

# Record of every submitted job id: one row per task, one column per stage
MAP_FILE="logs/Exp/submit_chain/chain_$(date +%Y%m%d_%H%M%S).tsv"

declare -a stage_id   # stage_id[s] = array job id of stage s

# ---- stage 1: one array job over all tasks ----
task_str=$(IFS=,; echo "${TASKS[*]}")
first="${JOBS[0]}"
USER_RUN_TAG="${RUN_TAG:-}"
if [[ -n "${USER_RUN_TAG}" ]]; then
    [[ "${USER_RUN_TAG}" =~ ^[0-9]+$ ]] || { echo "RUN_TAG must be an integer: '${USER_RUN_TAG}'" >&2; exit 1; }
    jid=$(sbatch --parsable --array="${task_str}" --export=ALL,RUN_TAG="${USER_RUN_TAG}" "${SLURM_DIR}/${first}")
else
    jid=$(sbatch --parsable --array="${task_str}" "${SLURM_DIR}/${first}")
fi
jid="${jid%%;*}"   # strip cluster name if present
stage_id[0]="${jid}"
RUN_TAG="${USER_RUN_TAG:-${jid}}"   # shared folder_seed for all stages
echo "Submitted ${first} -> array job ${jid} (${#TASKS[@]} tasks: ${task_str})"
echo "RUN_TAG (folder_seed for all stages) = ${RUN_TAG}"

# ---- later stages: one array job each; task i waits only for task i of the previous stage ----
for ((s = 1; s < ${#JOBS[@]}; s++)); do
    job="${JOBS[$s]}"
    jid=$(sbatch --parsable --array="${task_str}" \
                 --dependency="aftercorr:${stage_id[$((s - 1))]}" \
                 --kill-on-invalid-dep=yes \
                 --export=ALL,RUN_TAG="${RUN_TAG}" \
                 "${SLURM_DIR}/${job}")
    jid="${jid%%;*}"
    stage_id[$s]="${jid}"
    echo "Submitted ${job} -> array job ${jid} (task i after task i of ${stage_id[$((s - 1))]})"
done

# ---- write the job-id map (task, then one job id per stage) ----
{
    printf "task"; for job in "${JOBS[@]}"; do printf "\t%s" "${job%.sh}"; done; printf "\n"
    for i in "${TASKS[@]}"; do
        printf "%s" "${i}"
        for ((s = 0; s < ${#JOBS[@]}; s++)); do
            printf "\t%s_%s" "${stage_id[$s]}" "${i}"
        done
        printf "\n"
    done
} > "${MAP_FILE}"

echo "Job-id map written to ${SUBMIT_DIR}/${MAP_FILE}"
echo "Check with:   squeue -u ${USER}"
echo "Cancel all:   scancel ${stage_id[*]}"
