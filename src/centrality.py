import networkx as nx
import pandas as pd
from contact_network import create_contact_network


def compute_centralities(G):
    """Compute centrality measurements of degree, harmonic, and eigenvector centrality for 
    every node in the network. This is a simple network being considered, so edge weights are
    ignored.

    Parameter
    ----------
    G : networkx.Graph
        Simple unweighted contact network graph for the dataset

    Returns
    ----------
    centrality : pandas.DataFrame
        One row per node in the network with columns for node, degree, harmonic, and eigenvector centrality.
    """   

    # calculate degree for each node
    degree = dict(G.degree())

    # calculate harmonic centrality for each node
    harmonic = nx.harmonic_centrality(G)

    # calculate eigenvector centrality
    eigenvector = nx.eigenvector_centrality(G, max_iter=1000)

    # create df with all centrality values for each node
    centrality = pd.DataFrame({"degree": degree, "harmonic": harmonic, "eigenvector": eigenvector })
    centrality.index.name = "node"
    return centrality.reset_index()


# code that only runs when this file is directly executed
if __name__ == "__main__":
    centrality = compute_centralities(create_contact_network())
    print("Rows:", len(centrality))
    for measure in ["degree", "harmonic", "eigenvector"]:
        print(f"\nTop 5 by {measure}:")
        print(centrality.nlargest(5, measure)[["node", measure]].to_string(index=False))

