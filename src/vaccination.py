import argparse
import random
import pandas as pd
from contact_network import create_contact_network
from centrality import compute_centralities
from sir import outbreak_size


def rank_nodes(G):
    """Rank students for each of the desired vaccination strategies of higest degree,
    harmonic, eigenvecor, and strength (total contact time per node). Then also random
    and lowest degree for some control groups.

    Parameters
    ----------
    G : networkx.Graph
        Weighted contact network of the dataset.

    Returns
    ----------
    rankings : dict
        {strategy: list of nodes}, with the first node to be vaccinated listed first.
    """

    # create df of centrality measurements
    table = compute_centralities(G)

    # add strength column for student's total contact time
    table["strength"] = table["node"].map(dict(G.degree(weight="weight")))

    # initialize to store ranking of nodes
    rankings = {}

    # loop through measurements and sort nodes
    for measure in ["degree", "harmonic", "eigenvector", "strength"]:
        order = table.sort_values(measure, ascending=False, kind="stable")
        rankings[measure] = order["node"].tolist()

    # negative control of vaccinated least central students
    rankings["lowest_degree"] = rankings["degree"][::-1]

    return rankings


def simulate_vaccination(G, rankings, k_values, beta, gamma, trials):
    """Simulate the outbreak of an infectious disease after vaccinating a set number, k,
    of students under each strategy.

    Vaccinated students start in the "recovered" state. Each outbreak simulation starts at
    a random unvaccinated student in the network.

    Parameters
    ----------
    G : networkx.Graph
        Contact network of the dataset.
    rankings : dict
        Ouput of nodes ranked by vaccination strategy in rank_nodes
    k_values : list of int
        Set number of students to vaccinate in each simulation for all strategies
    beta, gamma : float
        SIR transmission and recovery probabilities that were set for entire project
    trials : int
        Number of outbreaks per strategy and value of k

    Returns
    ----------
    results : pandas.DataFrame
        One row per strategy and k with columns for strategy, k, mean_outbreak, p_large (probability
        of an outbreak infecting over 10% of nodes)
    """

    nodes = list(G.nodes())
    large_cutoff = 0.1 * len(nodes)

    # initialize array for rows
    rows = []

    # loop through number of vaccinated students
    for k in k_values:
        # loop through targeted measurements and one random
        for strategy in list(rankings) + ["random"]:
            sizes = []
            # select who is vaccinated
            for _ in range(trials):
                if strategy == "random":
                    immune = random.sample(nodes, k)   # new random set each trial
                else:
                    immune = rankings[strategy][:k]
                immune_set = set(immune)
                # selected infected index case from susceptible nodes
                start = random.choice([n for n in nodes if n not in immune_set])
                sizes.append(outbreak_size(G, start, beta, gamma, immune))
            rows.append({"strategy": strategy, "k": k,
                         "mean_outbreak": sum(sizes) / trials,
                         "p_large": sum(s > large_cutoff for s in sizes) / trials})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--beta", type=float, default=0.06)
    parser.add_argument("--gamma", type=float, default=1.0)
    parser.add_argument("--trials", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--output", default="results/vaccination.csv")
    args = parser.parse_args()

    random.seed(args.seed)
    G = create_contact_network()
    rankings = rank_nodes(G)
    results = simulate_vaccination(G, rankings, [0, 5, 10, 20, 30],
                                   args.beta, args.gamma, args.trials)
    results.to_csv(args.output, index=False)
    print(results.pivot(index="k", columns="strategy", values="mean_outbreak").round(1))