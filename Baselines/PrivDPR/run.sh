#!/bin/bash

export TF_CPP_MIN_LOG_LEVEL=3
export TF_XLA_FLAGS="--tf_xla_auto_jit=2"
export OMP_NUM_THREADS=$(nproc --all)
export MKL_NUM_THREADS=$(nproc --all)
export OPENBLAS_NUM_THREADS=$(nproc --all)
export NUMEXPR_NUM_THREADS=$(nproc --all)
export TF_NUM_INTRAOP_THREADS=$(nproc --all)
export TF_NUM_INTEROP_THREADS=2
export TF_FORCE_GPU_ALLOW_GROWTH=true

source ~/miniconda3/etc/profile.d/conda.sh # Or path to where your conda is
conda activate privdpr # replace with environment name

for i in 0 1 2 3 4 5 6 7 8 9; do
    for e in 0.5 1 2 5 10 20; do
        nice -n 10 python3 PrivDPR_mem_saving.py --run_id "$i" --epsilon "$e" --dataset "InfectDublin" --data_path "../../Data/InfectDublin/edge_list.txt"
        nice -n 10 python3 PrivDPR_mem_saving.py --run_id "$i" --epsilon "$e" --dataset "Gnutella25" --data_path "../../Data/Gnutella25/edge_list.txt"
        nice -n 10 python3 PrivDPR_mem_saving.py --run_id "$i" --epsilon "$e" --dataset "Digg" --data_path "../../Data/Digg/edge_list.txt"
        nice -n 10 python3 PrivDPR_mem_saving.py --run_id "$i" --epsilon "$e" --dataset "Rabobank" --data_path "../../Data/Rabobank/edge_list.txt"
        nice -n 10 python3 PrivDPR_mem_saving.py --run_id "$i" --epsilon "$e" --dataset "Epinions" --data_path "../../Data/Epinions/edge_list.txt"
    done
done

conda deactivate
