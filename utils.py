import networkx as nx
import matplotlib.pyplot as plt
import pickle
import numpy as np
from scipy.stats import laplace

# MATPLOTLIB BOILERPLATE
COLOURS = plt.rcParams['axes.prop_cycle'].by_key()['color']
font_size = 14
ticks_fontsize = font_size - 2.5
legend_font_size = font_size - 2
title_font_size = font_size + 1
settings = {
    'font.size': font_size,
    'font.family': "serif", 
    "mathtext.fontset": "dejavuserif",  #cm
    'figure.titlesize': title_font_size,
    'figure.autolayout': True,
    'legend.fontsize': legend_font_size,
    'axes.titlesize': font_size,
    'axes.labelsize': font_size - 1,
    'ytick.labelsize': ticks_fontsize,
    'xtick.labelsize': ticks_fontsize,
    'hatch.linewidth': 0.8,
    'xtick.minor.pad': 1,
    'axes.labelpad': 3,
    'axes.grid': True,
    'grid.linestyle': '--',
    'grid.linewidth': 0.4,
    'grid.alpha': 0.8,
    'axes.axisbelow': True,
    'legend.framealpha': 1,
    'legend.edgecolor': 'black',
    'legend.fancybox': False,
    'legend.handletextpad': 0.2,
    'legend.columnspacing': 0.5,
    'figure.dpi': 800,
    'figure.max_open_warning': 0,
    'legend.facecolor': 'white',
    'lines.linewidth': 1,
    'errorbar.capsize': 3,  
    'lines.markeredgewidth': 0.5, 
    'lines.markersize': 3,
    'axes.formatter.limits':  [-3, 3],
}
plt.rcParams.update(settings)


def draw(G, with_labels=True, title=None, exclude_isolates=False, save_name=None):
    if exclude_isolates:
        G.remove_nodes_from(list(nx.isolates(G)))
    nx.draw(G, pos=nx.spring_layout(G, seed=0), with_labels=with_labels, node_color='skyblue')
    if title:
        plt.title(title)
    plt.show()
    if save_name:
        plt.savefig(save_name)


def draw2(G, H, with_labels=True, title=None, title_1=None, title_2=None, exclude_isolates=False, save_name=None):
    if exclude_isolates:
        G.remove_nodes_from(list(nx.isolates(G)))
        H.remove_nodes_from(list(nx.isolates(H)))
    fig, axes = plt.subplots(nrows=1, ncols=2)
    nx.draw(G, pos=nx.spring_layout(G, seed=0), with_labels=with_labels, node_color='skyblue', ax=axes[0])
    nx.draw(H, pos=nx.spring_layout(H, seed=0), with_labels=with_labels, node_color='skyblue', ax=axes[1])
    if title:
        plt.title(title)
    if title_1:
        axes[0].set_title(title_1)
    if title_2:
        axes[1].set_title(title_2)
    plt.show()
    if save_name:
        plt.savefig(save_name)


def load_nx_pkl(path):
    with open(path, 'rb') as f:
        G = pickle.load(f)
    return G

def save_pkl(obj, path):
    with open(path, 'wb') as f:
        pickle.dump(obj, f)


def laplace_mechanism(x, sensitivity, epsilon):
    if sensitivity == 0:
        return x
    return int(x + np.random.laplace(loc=0, scale=sensitivity/epsilon))

def bounded_laplace_mechanism(x, sensitivity, epsilon, lower, upper):
    #Source: Bounded Laplace mechanism (Holohan et al., 2018).
    if sensitivity == 0:
        return x
    scale = sensitivity / epsilon
    # Inverse CDF sampling restricted to [a, b]:
    # sample u ~ Uniform(F(a), F(b)), apply inverse Laplace CDF
    cdf_lower = laplace.cdf(lower, loc=x, scale=scale)
    cdf_upper = laplace.cdf(upper, loc=x, scale=scale)
    u = np.random.uniform(cdf_lower, cdf_upper)
    return float(laplace.ppf(u, loc=x, scale=scale))


def geometric_mechanism(x, sensitivity, epsilon): # x is an integer
    if sensitivity == 0:
        return x
    p = 1 - np.exp(-epsilon/sensitivity)
    z = np.random.geometric(p) - np.random.geometric(p)
    return x + z


def truncated_geometric_mechanism(x, sensitivity, epsilon, lower, upper):
    if sensitivity == 0:
        return x
    """
    Truncated on two sides.
    sensitivity: L1 sensitivity (Delta)
    lower, upper: output support bounds [lower, upper] (inclusive)
    Source: Ghosh, Roughgarden, Sundararajan, "Universally Utility-Maximizing Privacy Mechanisms," STOC 2009 (journal version: SIAM J. Computing, 2012)
    """
    def _geom_cdf(m, alpha):
        # CDF of the (unshifted) two-sided geometric distribution at integer m.
        if m < 0:
            return alpha ** (-m) / (1 + alpha)
        return 1 - alpha ** (m + 1) / (1 + alpha)
    
    rng = np.random.default_rng()
    alpha = np.exp(-epsilon / sensitivity)
    ks = np.arange(lower, upper + 1)
    probs = (1 - alpha) / (1 + alpha) * alpha ** np.abs(ks - x)
    # fold tail mass onto boundaries
    probs[0]  = _geom_cdf(lower - x, alpha)
    probs[-1] = 1 - _geom_cdf(upper - x - 1, alpha)

    probs /= probs.sum()  # guard against float drift
    return int(rng.choice(ks, p=probs))


def edge_subdivide(G):
    S = nx.Graph()
    S.add_nodes_from([v for v in G.nodes()])
    subdivided_partition = len(G.nodes()) # This index onwards are subdivision nodes.
    for (u, v) in G.edges():
        x = len(S.nodes())
        S.add_node(x)
        S.add_edges_from([(u, x), (x, v)])
    return S, subdivided_partition # This index onwards are nodes belonging to the subdivision partition.


def edge_merge(S, subdivided_partition):
    for u, v in S.edges():
        assert not (u < subdivided_partition and v < subdivided_partition)
        assert not (u > subdivided_partition and v > subdivided_partition)
    G = nx.Graph()
    for w in range(subdivided_partition, S.number_of_nodes()):
        assert (len(S[w]) == 2)
        u, v = list(S[w])
        G.add_edge(u, v)
    return G


def degree_distribution(G, max_degree=None):
    if not max_degree:
        max_degree = G.number_of_nodes() - 1
    histogram = [0 for d in range(max_degree+1)]
    for v in G.nodes():
        histogram[len(G[v])] += 1
    return histogram


def joint_degree_distribution(G, max_degree=None):
    if not max_degree:
        max_degree = G.number_of_nodes() - 1
    jdm = [[0]*(max_degree+1) for i in range(max_degree+1)]
    jdm = np.array(jdm)
    for v, w in G.edges():
        dv = len(G[v])
        dw = len(G[w])
        jdm[dv][dw] += 1
        jdm[dw][dv] += 1
    return jdm
