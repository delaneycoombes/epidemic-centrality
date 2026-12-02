import random
from contact_network import create_contact_network
from sir import outbreak_size

# set infectiousness for one round, then recovered
gamma = 1.0

# set outbreaks per beta value
runs = 300

random.seed(1)

# build contact network and identify nodes
G = create_contact_network()
nodes = list(G.nodes())

# threshold estimate
degrees = [d for _, d in G.degree()]
mean_excess_degree = sum(d * d for d in degrees) / sum(degrees) - 1
print("mean degree:", round(sum(degrees) / len(degrees), 1),
      "| threshold beta ~", round(1 / mean_excess_degree, 4))

# loop through beta values
for beta in [0.05, 0.06, 0.07, 0.08, 0.09]:
    # run 300 outbreak runs
    sizes = [outbreak_size(G, random.choice(nodes), beta, gamma) for _ in range(runs)]
    mean_fraction = sum(sizes) / len(sizes) / len(nodes)
    # identify large outbreaks affecting at least 10% students
    large = sum(s > 0.1 * len(nodes) for s in sizes) / len(sizes)
    print(beta, "| mean fraction infected:", round(mean_fraction, 2),
          "| P(large outbreak):", round(large, 2))
