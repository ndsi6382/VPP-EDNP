#!/bin/bash

export OMP_NUM_THREADS=$(nproc --all)
export MKL_NUM_THREADS=$(nproc --all)
export OPENBLAS_NUM_THREADS=$(nproc --all)
export NUMEXPR_NUM_THREADS=$(nproc --all)

# Arg 1: Dataset [InfectDublin, WikiVote, Gnutella25, Digg, Rabobank, Epinions]
# Arg 2: Method [edp, ndp, idp, vpp, piE, piV, PrivDPR] # or: [edp-jdd, ndp-jdd, idp-jdd, vpp-jdd] for InfectDublin

for e in 0.5 1 2 5 10 20; do
    nice -n -5 python3 measure.py 0 $1 $2 $e &
done

wait
