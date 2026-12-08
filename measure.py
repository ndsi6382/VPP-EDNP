METHODS = {
    "VPP-DD": "./Outputs-DD/",
    "VPP-JDD": "./Outputs-JDD/",
    "piV": "./Baselines/piE-piV/node_result/",
    "piE": "./Baselines/piE-piV/edge_result/",
    "PrivDPR": "./Baselines/PrivDPR/result/"
}
import os, sys, math, random, gc, pickle
gpu_id = ""
if len(sys.argv) >= 2:
    gpu_id = sys.argv[1]
os.environ["CUDA_VISIBLE_DEVICES"] = gpu_id
if gpu_id:
    os.environ["NX_CUGRAPH_AUTOCONFIG"] = "True"
else:
    os.environ["NX_CUGRAPH_AUTOCONFIG"] = "False"
os.environ["OMP_NUM_THREADS"] = str(os.cpu_count()) # // tot_worker)
os.environ["MKL_NUM_THREADS"] = str(os.cpu_count()) # // tot_worker)
os.environ["OPENBLAS_NUM_THREADS"] = str(os.cpu_count()) # // tot_worker)
os.environ["NUMEXPR_NUM_THREADS"] = str(os.cpu_count()) # // tot_worker)
os.environ["VECLIB_MAXIMUM_THREADS"] = str(os.cpu_count()) # // tot_worker)

import numpy as np
import networkx as nx
import networkit as nk
from tqdm import tqdm
from collections import Counter
from threading import Thread
from glob import glob
from collections.abc import Mapping

nk.engineering.setNumberOfThreads(os.cpu_count()) #// tot_worker)
nx.config.backends.parallel.active = True
nx.config.backends.parallel.n_jobs = os.cpu_count() #// tot_worker
nx.config.warnings_to_ignore.add("cache")


def merge_dicts_to_lists(dicts):
    def merge(*objs):
        if all(isinstance(obj, Mapping) for obj in objs):
            keys = set().union(*objs)
            return {
                key: merge(*(obj.get(key) for obj in objs))
                for key in keys
            }
        else: # Base case: lowest-level value → collect into list
            return list(objs)
    return merge(*dicts)


def exact_harmonic_diameter(G):
    n = G.numberOfNodes()
    sum_reciprocal_distances = 0
    count_pairs = 0
    def bfs(u):
        nonlocal sum_reciprocal_distances, count_pairs
        x = nk.distance.BFS(G, u, storePaths=False)
        x.run()
        dists = x.getDistances()
        for v in range(n):
            if u != v:
                d = dists[v]
                if d < float('inf'):
                    sum_reciprocal_distances += 1 / d
                    count_pairs += 1
    for i in tqdm(range(0,n,os.cpu_count()), desc="Harmonic Diameter. Running BFS"):
        threads = []
        for j in range(os.cpu_count()):
            if i+j >= n:
                break
            threads.append(Thread(target=bfs, args=(i+j,)))
            threads[j].start()
        for j in range(len(threads)):
            threads[j].join()
    if count_pairs == 0:
        return float('inf')  # completely disconnected
    harmonic_diameter = n * (n - 1) / sum_reciprocal_distances
    return harmonic_diameter
    

def single_metrics(G):
    Gk = nk.nxadapter.nx2nk(G)
    Gs = G.copy()
    Gs.remove_edges_from(nx.selfloop_edges(Gs))
    degseq = [d for _, d in G.degree()]
    degcnt = Counter(degseq)
    if len(G.nodes()) > 10000: # approximations
        x = nk.centrality.ApproxBetweenness(Gk, epsilon=0.01, delta=0.05) # https://dl.acm.org/doi/abs/10.1145/2556195.2556224
        x.run()
        betweenness = x.scores()
    else:
        betweenness = [y for x,y in sorted((v,c) for v,c in nx.betweenness_centrality(G).items())]
    h_diameter = exact_harmonic_diameter(Gk)
    del Gk; gc.collect()
    return {
        'local': {
            'Degree Distribution': [degcnt.get(i, 0) for i in range(max(degcnt)+1)],
            'Clustering Coefficient Distribution': [y for x,y in sorted((v,c) for v,c in nx.clustering(G).items())],
            'Betweenness Centrality Distribution': betweenness,
            'K-Core Distribution': [y for x,y in sorted((v,c) for v,c in nx.core_number(Gs).items())],
        },
        'global': {
            'Density': nx.density(G),
            'Harmonic Diameter': h_diameter,
            'Assortativity': nx.degree_assortativity_coefficient(G),
            'Number of Nodes': G.number_of_nodes(),
            'Number of Edges': G.number_of_edges(),
        },
    }


def raw_measurement(dataset):
    with open(f"./Data/{dataset}/nx_adj.pkl", 'rb') as f:
        G = pickle.load(f)
    results = single_metrics(G)
    with open(f"./Measurements/{dataset}/dataset.pkl", 'wb') as f:
        pickle.dump(results, f)
    print('\n\n')


def private_measurement(dataset, method, epsilon):
    results_list = list()
    if method in ["edp", "ndp", "idp", "vpp"]:
        trials = glob(f"./{METHODS["VPP-DD"]}/{dataset}/nx_adj_{method}_eps{float(epsilon)}_i*.pkl")
    elif method in ["edp-jdd", "ndp-jdd", "idp-jdd", "vpp-jdd"]:
        trials = glob(f"./{METHODS["VPP-JDD"]}/{dataset}/nx_adj_{method[:3]}_eps{float(epsilon)}_i*.pkl")
    else:
        trials = glob(f"./{METHODS[method]}/{dataset}/nx_adj_eps{epsilon}_i*.pkl")
    for i, path in enumerate(trials):
        print(f"Evaluating {dataset}, {method}, Epsilon {epsilon}, Trial {i}.")
        with open(path, 'rb') as f:
            G = pickle.load(f)
        results = dict()
        results = single_metrics(G)
        results_list.append(results)
    if results_list:
        measurements = merge_dicts_to_lists(results_list)
        with open(f"./Measurements/{dataset}/{method}_eps{float(epsilon)}.pkl", 'wb') as f:
            pickle.dump(measurements, f)
        print('\n\n')

""" # for raw datasets
datasets = ["InfectDublin", WikiVote", "Gnutella25", "Digg", "Rabobank", "Epinions"]
for dataset in datasets:
    print(f"Measuring {dataset} dataset.")
    raw_measurement(dataset)
"""
#"""
print(sys.argv)
print(f"Using GPU {gpu_id if gpu_id else 'None'}.")
dataset = sys.argv[2]
method = sys.argv[3]
epsilon = float(sys.argv[4])
print(f"Measuring: {dataset}, {method}, {epsilon}.")
if os.path.exists(f"./Measurements/{dataset}/{method}_eps{epsilon}.pkl"):
    print(f"Skipping {dataset}, {method}, Epsilon {epsilon}. File exists.")
    exit()
else:
    private_measurement(dataset, method, epsilon)
#"""