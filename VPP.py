from utils import *
import numpy as np
from itertools import combinations
from ortools.linear_solver import pywraplp
from pyscipopt import Model, quicksum


def release_on_degree_distribution(G, max_degree, epsilon, dp, time_limit=60, optimality_gap=0.01):
    assert (max_degree > 0 and epsilon >= 0 and dp in ['edp', 'ndp', 'idp', 'vpp'])
    sensitivities = {
        "edp": {
            "edge count": 1,
            "vertex count": 0,
            "degree distribution": 4,
        },
        "ndp": {
            "edge count": max_degree,
            "vertex count": 1,
            "degree distribution": 2*max_degree-1,
        },
        "idp": {
            "edge count": 0,
            "vertex count": 0,
            "degree distribution": 2,
        },
        "vpp": {
            "edge count": 0,
            "vertex count": 1,
            "degree distribution": 1,
        },
    }

    print(f"Input graph: |V| = {G.number_of_nodes()}, |E| = {G.number_of_edges()}")
    q = degree_distribution(G, max_degree)

    if sensitivities[dp]['edge count'] == 0 and sensitivities[dp]['vertex count'] == 0:
        degree_distribution_epsilon = epsilon
    else:
        degree_distribution_epsilon = 0.9*epsilon
    if sensitivities[dp]['edge count'] > 0 and sensitivities[dp]['vertex count'] > 0:
        vertex_count_epsilon = 0.05*epsilon
        edge_count_epsilon = 0.05*epsilon
    else:
        vertex_count_epsilon = 0.1*epsilon
        edge_count_epsilon = 0.1*epsilon
    
    n_tilde = max(0, geometric_mechanism(G.number_of_nodes(), sensitivities[dp]['vertex count'], vertex_count_epsilon)) # Vertex Count
    w_tilde = max(0, geometric_mechanism(G.number_of_edges(), sensitivities[dp]['edge count'], edge_count_epsilon)) # Edge Count
    q_tilde = [truncated_geometric_mechanism(x, sensitivities[dp]['degree distribution'], degree_distribution_epsilon, 0, max_degree) for x in q] # Degree Distribution
    print(f"Estimated |V| = {n_tilde}, |E_T| = {w_tilde}")
    # Normalize histogram to sum to n_tilde
    sum_q_tilde = sum(q_tilde)
    q_tilde = {degree: freq * n_tilde / sum_q_tilde for degree, freq in enumerate(q_tilde) if degree > 0}#
    degrees = list(q_tilde.keys())
    
    print("\t Setting up solver.")
    solver = pywraplp.Solver.CreateSolver('SCIP')
    solver.SetSolverSpecificParametersAsString(f"""
        limits/gap = {optimality_gap}
        limits/time = {time_limit}
    """) # time limit in seconds
    f_vals = [q_tilde[d] for d in degrees]
    g_vars = [solver.IntVar(0, solver.infinity(), f"g_{d}") for d in degrees] # Decision variables: g_s >= 0 integer
    dev_vars = [solver.NumVar(0, solver.infinity(), f"dev_{d}") for d in degrees] # Auxiliary variables for absolute deviation
    for i in range(len(degrees)): # Constraints for absolute deviation: |g_s - f_s| <= dev_s
        solver.Add(g_vars[i] - f_vals[i] <= dev_vars[i])
        solver.Add(f_vals[i] - g_vars[i] <= dev_vars[i])
    solver.Add(solver.Sum(g_vars) == n_tilde) # Constraint: total vertices
    solver.Add(solver.Sum(g_vars[i] * degrees[i] for i in range(len(degrees))) == 2*w_tilde) # Constraint: total edges to be sampled (size of the subdivision partition)
    solver.Minimize(solver.Sum(dev_vars)) # Objective: minimise total deviation
    print("\t Solving...")
    status = solver.Solve() # SOLVE
    if status != pywraplp.Solver.OPTIMAL and status != pywraplp.Solver.FEASIBLE:
        print("No solution within set parameters.")
        return None
    q_tilde = {degrees[i]: int(g_vars[i].solution_value()) for i in range(len(degrees))}
    print("\t Solved. Generating graph...")
    if sum(degree * freq for degree, freq in q_tilde.items()) % 2 != 0:
        print("Solution invalid.")
        return None

    # Graph generation
    subdivision_vertices1 = [i + n_tilde for i in range(w_tilde)]; subdivision_vertices2 = [i + n_tilde for i in range(w_tilde)]
    np.random.shuffle(subdivision_vertices1); np.random.shuffle(subdivision_vertices2)
    subdivision_vertices = subdivision_vertices1 + subdivision_vertices2
    S_tilde = nx.Graph()
    i = 0; v = 0
    for degree, freq in q_tilde.items():
        for _ in range(freq):
            for __ in range(degree):
                S_tilde.add_edge(v, subdivision_vertices[i])
                i += 1
            v += 1
    G_tilde = edge_merge(S_tilde, n_tilde)
    print(f"Output graph: |V'| = {G_tilde.number_of_nodes()}, |E'| = {G_tilde.number_of_edges()}")
    """
    Alternative graph generation procedure
    degree_sequence = []
    for degree, freq in q_tilde.items():
        for _ in range(freq):
            degree_sequence.append(degree)
    assert(nx.is_graphical(degree_sequence))
    G_tilde = nx.random_degree_sequence_graph(degree_sequence, tries=10)
    """
    return G_tilde


def release_on_joint_degree_distribution(G, max_degree, epsilon, dp, time_limit=3600, optimality_gap=0.01):    
    assert (max_degree > 0 and epsilon >= 0 and dp in ['edp', 'ndp', 'idp', 'vpp'])
    print(f"Input graph: |V| = {G.number_of_nodes()}, |E| = {G.number_of_edges()}")  
    sensitivities = {
        "edp": {
            "edge count": 1,
            "vertex count": 0,
            "joint degree distribution": 4*max_degree - 3,
        },
        "ndp": {
            "edge count": max_degree,
            "vertex count": 1,
            "joint degree distribution": 2*(max_degree**2) - max_degree,
        },
        "idp": {
            "edge count": 0, # Full edge count.
            "vertex count": 0,
            "joint degree distribution": 2*max_degree - 1,
        },
        "vpp": {
            "edge count": 0,
            "vertex count": 1,
            "joint degree distribution": max_degree,
        },
    }
    
    if sensitivities[dp]['edge count'] >= 0:
        jdd_epsilon = 0.9 * sensitivities[dp]['joint degree distribution']
        edge_count_epsilon = 0.1 * sensitivities[dp]['edge count']
    else:
        jdd_epsilon = epsilon
        edge_count_epsilon = 0
    
    jdm = joint_degree_distribution(G, max_degree)
    jdm_tilde = jdm.astype(np.float64)
    w_tilde = max(0, geometric_mechanism(G.number_of_edges(), sensitivities[dp]['edge count'], edge_count_epsilon))
    for i in range(1, max_degree+1):
        for j in range(i, max_degree+1):
            est = truncated_geometric_mechanism(jdm_tilde[i][j], sensitivities[dp]['joint degree distribution'], jdd_epsilon, 0, max_degree)
            jdm_tilde[i][j] = est
            jdm_tilde[j][i] = est
    # normalize so that sum == 2|E|
    jdm_tilde *= 2*w_tilde / jdm_tilde.sum()

    print("\t Setting up solver.")
    model = Model()
    model.setParam("limits/time", time_limit) # in seconds
    model.setParam("limits/gap", optimality_gap) # 0.01 = 1% optimality gap
    # Variables
    J = {}
    for i in range(1, max_degree+1):
        for j in range(i, max_degree+1):
            J[i, j] = model.addVar(vtype="INTEGER", lb=0, name=f"J_{i}_{j}")
    n = {}
    for i in range(1, max_degree+1):
        n[i] = model.addVar(vtype="INTEGER", lb=0, name=f"n_{i}")
    # Constraints
    for i in range(1, max_degree+1):
        row_sum = quicksum(J[j, i] for j in range(1, i)) + J[i, i] + quicksum(J[i, j] for j in range(i + 1, max_degree + 1))
        model.addCons(row_sum == i * n[i])
    for i in range(1, max_degree+1): # Off diagonal
        for j in range(i+1, max_degree+1):
            model.addCons(J[i, j] <= n[i] * n[j])
    for i in range(1, max_degree+1): # Diagonal
        model.addCons(J[i, i] <= n[i] * (n[i] - 1))
    y = {}
    for i in range(1, max_degree+1):
        y[i] = model.addVar(vtype="INTEGER", lb=0, name=f"y_{i}") # integer quotient
        model.addCons(J[i, i] == 2 * y[i])
    # Objective
    dev = {}
    for i in range(1, max_degree+1):
        for j in range(i, max_degree+1):
            dev[i, j] = model.addVar(vtype="CONTINUOUS", lb=0, name=f"dev_{i}_{j}") # Absolute deviation variables
            model.addCons(dev[i, j] >= J[i, j] - jdm_tilde[i][j])
            model.addCons(dev[i, j] >= jdm_tilde[i][j] - J[i, j])
    model.setObjective(quicksum(dev.values()), "minimize") # L1 objective
    print("\t Solving...")
    model.optimize()
    if model.getStatus() != "optimal" and model.getStatus() != "gaplimit":
        print("No solution within set parameters.")
        return None
    print("\t Solved. Generating graph...")
    repaired = np.zeros((max_degree+1, max_degree+1), dtype=np.int64)
    for i in range(1, max_degree+1):
        for j in range(i, max_degree+1):
            val = round(model.getVal(J[i,j]))
            repaired[i,j] = val
            repaired[j,i] = val
    jdm_dict = {}
    for i in range(1, repaired.shape[0]):
        row = {}
        for j in range(1, repaired.shape[1]):
            if repaired[i, j]:
                row[j] = int(repaired[i, j])
        if row:
            jdm_dict[i] = row
    G_tilde = nx.joint_degree_graph(jdm_dict)
    print(f"Output graph: |V'| = {G_tilde.number_of_nodes()}, |E'| = {G_tilde.number_of_edges()}")
    return G_tilde
