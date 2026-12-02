import argparse
import random
import pandas as pd
from contact_network import create_contact_network
from centrality import compute_centralities
from sir import outbreak_size
from make_figures import plot_centrality_vs_outbreak


def simulate_from_nodes(G, beta, gamma, runs):
    # to - do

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
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--output", default="results/outbreak_sizes.csv")
    args = parser.parse_args()

    random.seed(args.seed)

    # network, centralities, and simulated outbreaks for every starting node
    G = create_contact_network()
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

    # figures
    plot_centrality_vs_outbreak(table, "mean_outbreak",
                                "figures/centrality_vs_outbreak.png")
    plot_centrality_vs_outbreak(table, "p_large",
                                "figures/centrality_vs_p_large.png")