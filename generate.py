from VPP import *
import sys, os

print(sys.argv[1:])
metric = sys.argv[1].lower()
dataset = sys.argv[2]
dp = sys.argv[3]
epsilon = float(sys.argv[4])
trial = sys.argv[5]

dataset_max_degrees = {
    "InfectDublin": 50,
    "WikiVote": 500,
    "Gnutella25": 50,
    "Digg": 250,
    "Rabobank": 1000,
    "Epinions": 1000,
}

with open(f"./Data/{dataset}/nx_adj.pkl", 'rb') as f:
    G = pickle.load(f)

if os.path.exists(f"./Outputs-{metric.upper()}/{dataset}/nx_adj_{dp}_eps{epsilon}_i{trial}.pkl"):
    print(f"Output already exists for: {dataset} {dp} {epsilon} {trial}.")
    sys.exit()

match metric:
    case "dd": G_tilde = release_on_degree_distribution(G, dataset_max_degrees[dataset], epsilon, dp)
    case "jdd": G_tilde = release_on_joint_degree_distribution(G, dataset_max_degrees[dataset], epsilon, dp, time_limit=86400) # recommend >= 1hr for 1000+node graphs
    case _: print("Invalid metric given."); sys.exit()

if G_tilde:
    with open(f"./Outputs-{metric.upper()}/{dataset}/nx_adj_{dp}_eps{epsilon}_i{trial}.pkl", 'wb') as f:
        pickle.dump(G_tilde, f)
    print(f"Finished {dataset} {dp} {epsilon} {trial}.")
    sys.exit()
print(f"Failed {dataset} {dp} {epsilon} {trial}.")
with open("failed_run_log.txt", 'a') as f:
    f.write(f"{metric} {dataset} {dp} {epsilon} {trial}\n")
