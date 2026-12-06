import argparse
import random
import networkx as nx
import pandas as pd
from contact_network import create_contact_network
from dynamic_contact_network import create_contact_events
from centrality import compute_centralities
from sir import outbreak_size
from calibrate import calibrate_beta
from vaccination import rank_nodes, simulate_vaccination
from make_figures import (graph_contact_network, animate_contact_network,
                          plot_centrality_vs_outbreak, plot_vaccination)


def simulate_from_nodes(G, beta, gamma, runs):
    """Run many SIR outbreak simulations starting from every node as the index case.

    Parameters
    ----------
    G : networkx.Graph
        Contact network for the dataset
    beta, gamma : float
        SIR transmission and recovery probabilities set for project.
    runs : int
        Number of outbreaks per starting node as index case.

    Returns
    ----------
    results : pandas.DataFrame
        One row per node with columns for node, mean_outbreak and p_large.
    """

    # identify the cutoff for large outbreaks (10% of students)
    large_cutoff = 0.1 * G.number_of_nodes()

    # initialize empty list
    rows = []

    # loop through nodes and run outbreak simulation and record results
    for node in G.nodes():
        sizes = [outbreak_size(G, node, beta, gamma) for _ in range(runs)]
        rows.append({"node": node,
                     "mean_outbreak": sum(sizes) / runs,
                     "p_large": sum(s > large_cutoff for s in sizes) / runs})
    return pd.DataFrame(rows)

# code that only runs when this file is directly executed
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--beta", type=float, default=0.06,
                        help="transmission probability per neighbor per step")
    parser.add_argument("--gamma", type=float, default=1.0,
                        help="recovery probability per step")
    parser.add_argument("--runs", type=int, default=200,
                        help="outbreaks per starting node")
    parser.add_argument("--trials", type=int, default=2000,
                        help="outbreaks per strategy and k in the vaccination study")
    parser.add_argument("--calibrate", action="store_true",
                        help="print a beta calibration table before the main analysis")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--output", default="results/outbreak_sizes.csv")
    parser.add_argument("--vaccination_output", default="results/vaccination.csv")
    args = parser.parse_args()

    random.seed(args.seed)

    # network, centralities, and simulated outbreaks for every starting node
    G = create_contact_network()
        if args.calibrate:
        cal, threshold = calibrate_beta(G, [0.05, 0.06, 0.07, 0.08, 0.09],
                                        args.gamma, 300)
        print("Calibration (threshold beta ~", round(threshold, 4), ")")
        print(cal.round(2).to_string(index=False))
    centrality = compute_centralities(G)
    outbreaks = simulate_from_nodes(G, args.beta, args.gamma, args.runs)
    table = centrality.merge(outbreaks, on="node")
    table.to_csv(args.output, index=False)
    print("Saved", args.output, "-", len(table), "rows")

    # Spearman rank correlation of each centrality with outbreak size
    measures = ["degree", "harmonic", "eigenvector"]
    print(table[measures + ["mean_outbreak", "p_large"]]
          .corr(method="spearman")[["mean_outbreak", "p_large"]]
          .loc[measures])

    # targeted vaccination study
    rankings = rank_nodes(G)
    vaccination = simulate_vaccination(G, rankings, [0, 5, 10, 20, 30],
                                       args.beta, args.gamma, args.trials)
    vaccination.to_csv(args.vaccination_output, index=False)
    print("Saved", args.vaccination_output)
    print(vaccination.pivot(index="k", columns="strategy",
                            values="mean_outbreak").round(1))
    
    # figures
    pos = nx.spring_layout(G, weight="weight", seed=42)
    graph_contact_network(G, pos)
    plot_centrality_vs_outbreak(table, "mean_outbreak",
                                "figures/centrality_vs_outbreak.png")
    plot_centrality_vs_outbreak(table, "p_large",
                                "figures/centrality_vs_p_large.png")
    plot_vaccination(args.vaccination_output)

    # animation of the dynamic network 
    G_nodes, events = create_contact_events()
    animate_contact_network(G_nodes, events, pos)

    print("Done. Results are in results/ and figures are in figures/.")
    