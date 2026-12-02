import argparse
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.lines import Line2D
from contact_network import create_contact_network
from dynamic_contact_network import create_contact_events


def class_color(G):
    # TO - DO

    # identify all unique classes
    class_of = nx.get_node_attributes(G, "student_class")   # {node: class}
    classes = sorted(set(class_of.values()))

    # give each class a color
    cmap = plt.get_cmap("tab10")
    return {c: cmap(k) for k, c in enumerate(classes)}


def graph_contact_network(G, pos, filename="figures/contact_network.png"):
    # To - Do

    # color nodes by class
    class_colors = class_color(G)
    nodes = list(G.nodes())
    colors = [class_colors[G.nodes[n]["student_class"]] for n in nodes]

    # create figure and networkx graph
    fig, ax = plt.subplots(figsize=(9, 9))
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
    # To - do

    # animation settings (one frame every 5 min, shown 10 frames per sec)
    step = 1800
    fps = 10

    # color nodes by class
    class_colors = class_color(G)
    nodes = list(G.nodes())
    colors = [class_colors[G.nodes[n]["student_class"]] for n in nodes]

    # identify frame times, skipping empty stretches
    starts = events["start_time"].to_numpy()
    ends = events["end_time"].to_numpy()
    first_time = int(starts.min())
    times = [t for t in range(first_time, int(ends.max()) + 1, step)
             if ((starts <= t) & (t < ends)).any()]

    # create figure
    fig, ax = plt.subplots(figsize=(6, 6), dpi=70)

    def draw(frame):
        # draw one frame
        t = times[frame]
        H = graph_at_time(G, events, t)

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

# code that only runs when this file is directly executed
if __name__ == "__main__":
    # static network (weighted, aggregated) and dynamic network (nodes + events)
    G_static = create_contact_network()
    G_nodes, events = create_contact_events()

    # fixed layout for every figure
    pos = nx.spring_layout(G_static, weight="weight", seed=42)
<<<<<<< HEAD
    pd.DataFrame(pos, index=["x", "y"]).T.to_csv("figures/layout.csv")
=======
>>>>>>> graph-contact-network

    graph_contact_network(G_static, pos)
    animate_contact_network(G_nodes, events, pos)