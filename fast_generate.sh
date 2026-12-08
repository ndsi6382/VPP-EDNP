#!/bin/bash

export OMP_NUM_THREADS=$(nproc --all)
export MKL_NUM_THREADS=$(nproc --all)
export OPENBLAS_NUM_THREADS=$(nproc --all)
export NUMEXPR_NUM_THREADS=$(nproc --all)

# Arg 1: Metric [dd, jdd]
# Arg 2: Dataset ["InfectDublin", WikiVote, Gnutella25, Digg, Rabobank, Epinions]
# Arg 3: DP Variant [edp, ndp, idp, vpp]

for x in {1..10}; do  # redo failures in case they happen.
    for i in 0 1 2 3 4 5 6 7 8 9; do
        for e in 0.5 1 2 5 10 20; do
            nice -n -1 python3 generate.py $1 "$2" $3 $e $i &
        done
        wait
    done
done
