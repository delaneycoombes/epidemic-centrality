import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.lines import Line2D
from scipy.stats import spearmanr
from contact_network import create_contact_network
from dynamic_contact_network import create_contact_events


def class_color(G):
    """Assign a designated color to each class to color nodes in graphs.

    Parameters
    ----------
    G : networkx.Graph
        Graph of nodes with attached student_class attributes

    Returns
    ----------
    colors : dict
        {class name: RGBA color}.
    """

    # identify all unique classes
    class_of = nx.get_node_attributes(G, "student_class")   # {node: class}
    classes = sorted(set(class_of.values()))

    # give each class a color
    cmap = plt.get_cmap("tab10")
    return {c: cmap(k) for k, c in enumerate(classes)}


def graph_contact_network(G, pos, filename="figures/contact_network.png"):
    """Draw the static contact network with nodes colored by class"

    Parameters
    ----------
    G : networkx.Graph
        Static contact network of the dataset
    pos : dict
        {node: (x, y)} layout of nodes 
    filename : str
        Output image path to figures folder

    Returns
    ----------
    filename : str
        Path of the saved image
    """

    # color nodes by class
    class_colors = class_color(G)
    nodes = list(G.nodes())
    colors = [class_colors[G.nodes[n]["student_class"]] for n in nodes]

    # create figure and networkx graph
    fig, ax = plt.subplots(figsize=(6, 6))
    nx.draw_networkx(G, pos=pos, ax=ax, with_labels=False, nodelist=nodes,
                     node_color=colors, node_size=40, edgecolors="k",
                     linewidths=0.4, width=0.4, edge_color="0.7")

    # add legend for class color
    handles = [Line2D([], [], marker="o", ls="", color=c, label=k)
               for k, c in class_colors.items()]
    ax.legend(handles=handles, title="Class", loc="upper right")

    # format figure
    ax.set_title("SocioPatterns high school contact network (2012)")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)
    return filename


def animate_contact_network(G, events, pos):
    """Animate the dynamic contact network.

    Each frame represents a 15-minute window and displays contacts within it, with
    all students in fixed positions and colored by class. Edges appear and disappear
    as the frames change, and no contact frames are skipped.

    Parameters
    ----------
    G : networkx.Graph
        Node only graph from create_contact_events
    events : pandas.DataFrame
        Contact events table from create_contact_events
    pos : dict
        {node: (x, y)} layout of nodes 

    Returns
    ----------
    filename : str
        Path of the saved image
    """

    # animation settings (one frame every 15 min, show 5 frames per sec)
    step = 900
    fps = 5

    # color nodes by class
    class_colors = class_color(G)
    nodes = list(G.nodes())
    colors = [class_colors[G.nodes[n]["student_class"]] for n in nodes]

    # identify frame times, skipping empty stretches
    starts = events["start_time"].to_numpy()
    ends = events["end_time"].to_numpy()
    first_time = int(starts.min())
    times = [t for t in range(first_time, int(ends.max()) + 1, step)
             if ((starts < t + step) & (ends > t)).any()]
    print("frames:", len(times))

    # create figure
    fig, ax = plt.subplots(figsize=(6, 6), dpi=70)

    def draw(frame):
        # draw one frame
        t = times[frame]
        active = events[(starts < t + step) & (ends > t)]
        H = G.copy()
        H.add_edges_from(zip(active["i"].astype(int), active["j"].astype(int)))

        ax.clear()
        nx.draw_networkx(H, pos=pos, ax=ax, with_labels=False, nodelist=nodes,
                         node_color=colors, node_size=40, edgecolors="k",
                         linewidths=0.3, width=1, edge_color="tab:red")

        # day number and time into that day, from the first contact
        elapsed = t - first_time
        ax.set_title(f"Day {elapsed // 86400 + 1}, +{(elapsed % 86400) // 3600}h "
                     f"{(elapsed % 3600) // 60:02d}m   ({H.number_of_edges()} contacts)")
        ax.axis("off")

    # animate all frames and save file
    anim = FuncAnimation(fig, draw, frames=len(times), interval=1000 / fps)
    anim.save("figures/contact_network.gif", writer=PillowWriter(fps=fps))
    plt.close(fig)


def plot_centrality_vs_outbreak(table, outcome="mean_outbreak",
                                filename="figures/centrality_vs_outbreak.png"):
    """Create scatter plot of each centrality measurement against its outbeak results.

    Draws three side-by-side graphs for degree, harmoic, and eigenvector centrality with each
    dot on the graph representing a student as the index case. The graph also displays the Spearman
    rank correlation between that centrality and the outcome.

    Parameters
    ----------
    table : pandas.DataFrame
        One row per student with columns for degree, harmonic, eigenvector, mean_outbreak, and p_large.
    outcome : str
        Column to plot of the y-axis: mean_outbreak or p_large
    filename : str
        Output image path

    Returns
    ----------
    filename : str
        Path of the saved image
    """
    
    # map columns to y-axis label
    labels = {"mean_outbreak": "Mean outbreak size (nodes infected)",
          "p_large": "P(large outbreak)"}

    # create figure
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)

    # loop through centrality panels to assign spearman correlation (rho) and plot
    for ax, measure in zip(axes, ["degree", "harmonic", "eigenvector"]):
        rho, p = spearmanr(table[measure], table[outcome])
        ax.scatter(table[measure], table[outcome], s=20, alpha=0.7)
        ax.set_xlabel(measure.capitalize() + " centrality")
        ax.set_title(f"Spearman rho = {rho:.2f}")

    # format figure
    axes[0].set_ylabel(labels[outcome])
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)
    return filename


def plot_vaccination(csv_path="results/vaccination.csv",
                     filename="figures/vaccination.png"):
    """Create plots of the mean outbreak size against the number of students vaccinated.

    The graph displays one line per each vaccination strategy: degree, harmonic, eigenvector,
    strength, the random baseline (dashed gray) and the lowest degree for a negative control
    (dotted black).

    Parameters
    ----------
    csv_path : str
        Vaccination results with columns for strategy, k, mean_outbreak and p_large from run_simulation.py
        or vaccination.py
    filename : str
        Output image path

    Returns
    ----------
    filename : str
        Path of the saved image
    """

    table = pd.read_csv(csv_path)

    # assign colors and line styles to vaccination strategies
    styles = {"degree":        {"color": "tab:blue",   "ls": "-"},
              "harmonic":      {"color": "tab:orange", "ls": "-"},
              "eigenvector":   {"color": "tab:green",  "ls": "-"},
              "strength":      {"color": "tab:purple", "ls": "-"},
              "random":        {"color": "gray",       "ls": "--"},
              "lowest_degree": {"color": "black",      "ls": ":"}}

    # create plot
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for strategy, style in styles.items():
        rows = table[table["strategy"] == strategy].sort_values("k")
        ax.plot(rows["k"], rows["mean_outbreak"], marker="o", label=strategy, **style)

    # format figure
    ax.set_xlabel("Number vaccinated (k)")
    ax.set_ylabel("Mean outbreak size (students infected)")
    ax.set_title("Targeted vaccination vs. random")
    ax.legend()
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)
    return filename
    

# code that only runs when this file is directly executed
if __name__ == "__main__":
    # static network (weighted, aggregated) and dynamic network (nodes + events)
    G_static = create_contact_network()
    G_nodes, events = create_contact_events()

    # fixed layout for every figure
    pos = nx.spring_layout(G_static, weight="weight", seed=42)

    graph_contact_network(G_static, pos)
    animate_contact_network(G_nodes, events, pos)

    # results figures, drawn from the saved CSV files
    table = pd.read_csv("results/outbreak_sizes.csv")
    plot_centrality_vs_outbreak(table, "mean_outbreak",
                                "figures/centrality_vs_outbreak.png")
    plot_centrality_vs_outbreak(table, "p_large",
                                "figures/centrality_vs_p_large.png")
    plot_vaccination()