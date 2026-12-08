from VPP import *
from tqdm import tqdm
from pprint import pprint
from mpl_toolkits import mplot3d
from scipy.interpolate import griddata
np.random.seed(0)


#### DEGREE DISTRIBUTION & JOINT DEGREE DISTRIBUTION
print("Plotting Degree Distribution & Joint Degree Distribution")

rows = 1; cols = 2
fig, axes = plt.subplots(rows, cols, figsize=(6,3))
axes = axes.flatten()

def compare_notions(ax_idx, query, x_vals, epsilons, n_trials=1000, max_degree=None, include=['edp', 'ndp', 'idp', 'vpp']):
    if not max_degree:
        max_degree = max(x_vals)
    if query == "assortativity":
        assert E > 0 and variance > 0
        output_range = (-1, 1)
        f = bounded_laplace_mechanism
    else:
        output_range = (0, max_degree)
        f = truncated_geometric_mechanism
    sensitivities = {
        "edp": {
            "degree distribution": 4,
            "joint degree distribution": 4*max_degree - 3,
        },
        "ndp": {
            "degree distribution": 2*max_degree-1,
            "joint degree distribution": 2*(max_degree**2) - max_degree,
        },
        "idp": {
            "degree distribution": 2,
            "joint degree distribution": 2*max_degree,
        },
        "vpp": {
            "degree distribution": 1,
            "joint degree distribution": max_degree,
        },
    }
    print(f"Comparing {query}.")
    print("Tested epsilon values:", epsilons)
    eps_result = {k:[0,0,0,0] for k in epsilons} # edge, node, inc., vert.part.
    for eps in epsilons:
        for x in tqdm(x_vals, desc=f"Epsilon: {eps}"):
            for _ in range(n_trials):
                if 'edp' in include: eps_result[eps][0] += abs(x - f(x, sensitivities['edp'][query], eps, output_range[0], output_range[1])) / n_trials
                if 'ndp' in include: eps_result[eps][1] += abs(x - f(x, sensitivities['ndp'][query], eps, output_range[0], output_range[1])) / n_trials
                if 'idp' in include: eps_result[eps][2] += abs(x - f(x, sensitivities['idp'][query], eps, output_range[0], output_range[1])) / n_trials
                if 'vpp' in include: eps_result[eps][3] += abs(x - f(x, sensitivities['vpp'][query], eps, output_range[0], output_range[1])) / n_trials
    for k in eps_result.keys():
        for i in range(4):
            eps_result[k][i] /= len(x_vals)    
    if 'edp' in include: axes[ax_idx].plot(epsilons, [y[0] for y in eps_result.values()], label="Edge-DP", marker="o", color=COLOURS[0])
    if 'ndp' in include: axes[ax_idx].plot(epsilons, [y[1] for y in eps_result.values()], label="Node-DP", marker="o", color=COLOURS[1])
    if 'idp' in include: axes[ax_idx].plot(epsilons, [y[2] for y in eps_result.values()], label="Incidence-DP", marker="o", color=COLOURS[2])
    if 'vpp' in include: axes[ax_idx].plot(epsilons, [y[3] for y in eps_result.values()], label="VPP", marker="o", color=COLOURS[3])

    if ax_idx >= (rows-1)*cols:
        axes[ax_idx].set_xlabel(r"Privacy Budget ($\epsilon$)")
    axes[ax_idx].set_xscale("log", base=np.e)
    axes[ax_idx].set_xlim((min(epsilons), max(epsilons)))
    axes[ax_idx].set_xticks(epsilons)
    axes[ax_idx].set_xticklabels(epsilons, rotation=45)
    if ax_idx % cols == 0:
        axes[ax_idx].set_ylabel("Mean Absolute Error")
    if query == "assortativity":
        pass
        #axes[ax_idx].set_ylim(bottom=0)
    else:
        axes[ax_idx].set_title(f"{query.title()}")
        axes[ax_idx].set_ylim(bottom=1e-1)
        axes[ax_idx].set_yscale("log", base=10)
    axes[ax_idx].grid(True, which='both', linewidth=0.4, linestyle='--', alpha=0.8)
    axes[ax_idx].legend(fontsize=9, loc='best', frameon=True, framealpha=0.5)

epsilons = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20]
x_vals = [i for i in range(1, 10)] + [i for i in range(10, 100, 10)] + [i for i in range(100, 1100, 100)]
compare_notions(0, 'degree distribution', x_vals, epsilons, n_trials=100)
compare_notions(1, 'joint degree distribution', x_vals, epsilons, n_trials=100)
fig.tight_layout(pad=0.2)
fig.savefig(f"./Results/Queries/dd-jdd.pdf")

#legend_fig = plt.figure(figsize=(1, 1))
#handles, labels = axes[0].get_legend_handles_labels()
#legend = legend_fig.legend(handles=handles, labels=labels, ncol=1, loc='center',frameon=False)
#legend_fig.canvas.draw()
#bbox = legend.get_window_extent().transformed(legend_fig.dpi_scale_trans.inverted())
#legend_fig.tight_layout(pad=0,h_pad=0, w_pad=0)
#legend_fig.savefig(f"./Results/Queries/legend.pdf", bbox_inches=bbox)


#### ASSORTATIVITY
print("Plotting Assortativity")

fig = plt.figure(figsize=(10, 5))#, constrained_layout=True)
axes = []
for i in range(1, 3):
    ax = fig.add_subplot(1, 2, i, projection='3d')
    axes.append(ax)

E = 1000
max_degree = 100
variances = [0.1, 1, 10, 100, 1000, 10000, 100000]
epsilons = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20]
x_vals = np.linspace(-1, 1, 41)
n_trials = 1000

for a, include in enumerate([['idp', 'edp'], ['vpp', 'ndp']]):
    result = {
        'edp': [],
        'ndp': [],
        'idp': [],
        'vpp': [],
    }
    for variance in variances:
        asst_sensitivities = {
            "edp": ((16*E + 8) * max_degree**2) / ((E - 1)**2 * variance),
            "ndp": ((16*E + 8) * max_degree**3) / ((E - max_degree)**2 * variance),
            "idp": ((24*E + 9) * max_degree**2) / (2*(E - 1)**2 * variance),
            "vpp": ((24*E + 9) * max_degree**3) / (2*(E - max_degree)**2 * variance),
        }
        for eps in epsilons:
            for dp in include:
                error = 0
                print(asst_sensitivities[dp], dp, variance, E, max_degree)
                for x in tqdm(x_vals, desc=f"Var: {variance} | DP: {dp}| Eps: {eps}"):
                    for _ in range(n_trials):
                        error += (abs(x - bounded_laplace_mechanism(x, asst_sensitivities[dp], eps, -1, 1)) / n_trials) / len(x_vals)
                result[dp].append([eps, variance, error])
                print(dp, error)
    
    COLOURS3D = ['Reds_r', 'Blues_r']
    for c, dp in enumerate(include):
        x, y, z = [np.log(x[0]) for x in result[dp]], [np.log10(x[1]) for x in result[dp]], [x[2] for x in result[dp]]
        xi = np.linspace(min(x), max(x), 80)
        yi = np.linspace(min(y), max(y), 80)
        XI, YI = np.meshgrid(xi, yi)
        # interpolate z onto the grid
        ZI = griddata(points=np.column_stack([x, y]), values=z, xi=(XI, YI), method="linear")
        title = " and ".join(include).replace("edp", "Edge-DP").replace("idp", "Incidence-DP").replace("ndp", "Node-DP").replace("vpp", "VPP")
        sfc = axes[a].plot_surface(XI, YI, ZI, cmap=COLOURS3D[c], alpha=0.5, label=title.split(" and ")[c])
        axes[a].set_xlabel(r"Privacy Budget ($\epsilon$)")
        axes[a].set_xticks(x)
        axes[a].set_xticklabels([x[0] for x in result[dp]], fontsize=9)

        axes[a].set_ylabel(r"Variance ($\sigma^2$)")
        axes[a].set_yticks(y)
        axes[a].set_yticklabels([y[1] for y in result[dp]], fontsize=9)
        
        axes[a].set_zlabel(r"Mean Absolute Error")
        axes[a].set_zlim(bottom=0)
        axes[a].view_init(elev=20, azim=225)
        handles, labels = axes[a].get_legend_handles_labels()
        axes[a].legend(handles[::-1], labels[::-1], fontsize=12)
    
fig.suptitle("Assortativity")
#fig.tight_layout(pad=0.2)
fig.subplots_adjust(left=0.02, right=0.98, top=0.8, bottom=0.05, wspace=0)
plt.savefig("./Results/Queries/asstvty-3D.pdf")