import random


def run_sir(G, index, beta, gamma, immune=()):
    """Run a single SIR outbreak on a static contact network.

    Each node begins as susceptible, except for the initial infected
    node and any immune nodes. Infected nodes can transmit the disease
    to susceptible neighbors with probability beta and recover with
    probability gamma at each time step. State updates are synchronous.

    Parameters
    ----------
    G : networkx.Graph
        Static contact network representing individuals and their
        connections.
    index : int
        Node ID of the initial infected individual (index case).
    beta : float
        Probability of disease transmission between connected nodes.
    gamma : float
        Probability that an infected node recovers at each time step.
    immune : iterable, optional
        Node IDs that begin in the recovered state and cannot be infected.
        Defaults to an empty iterable.

    Returns
    -------
    dict
        Dictionary mapping each infected node ID to the time step at
        which it was first infected, including the initial index case.
    """
    
    # define model states: 0=S, 1=I, 2=R
    state = {v: 0 for v in G.nodes()}

    # immune nodes start as R
    for v in immune:
        state[v] = 2
    
    # initiate the outbreak and record infection time
    state[index] = 1
    xt = {index: 0}
    
    # track infected nodes and time
    infected = {index}
    t = 0

    # run loop until no infected nodes remain in the network
    while infected:
        t += 1
        # initalize sets to track new states in each step
        new_i = set()
        new_r = set()

        # decide who gets infected and who recovers in each step
        for v in infected:
            for u in G.neighbors(v):
                if state[u] == 0 and u not in new_i and random.random() < beta:
                    new_i.add(u)
            if random.random() < gamma:
                new_r.add(v)

        # apply the new infections and recoveries
        for u in new_i:
            state[u] = 1
            xt[u] = t
        for v in new_r:
            state[v] = 2
        infected = (infected - new_r) | new_i
        
    # return infection times
    return xt


def outbreak_size(G, index, beta, gamma, immune=()):
    """Identify the number of nodes ever infected, including the starting node."""
    return len(run_sir(G, index, beta, gamma, immune))

