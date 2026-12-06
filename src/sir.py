import random


def run_sir(G, index, beta, gamma, immune=()):
    """Run a single SIR outbreak on the static weighted contact
       network created from the data.

       Each step, every infectious node infects its susceptible neighbors with
       probaility beta and recovers with probability gamma. Edge weights are ignored.
       The outbreak simulation is stopped when there are no more infectious nodes remaining.

       Parameters
       ----------
       G : networkx.Graph
           Static contact network of the datafile.
       index : int
           Index node where outbreak starts
       beta : float
           Probability that an infectious node infects a susceptible neighbor
           in one step.
       gamma : float
           Probability that an infectious node recovers in one step
           (1.0 means infectious for exactly one step).
       immune : iterable of int, optional
           Nodes that start recovered (vaccinated) and can never be infected.

    Returns
    -------
    xt : dict
        {node: time step of infection} for every node ever infected. Index node = 0 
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
    """Identify the number of nodes ever infected, including the starting node.

    Parameters
    ----------
    G : networkx.Graph
        Static contact network.
    index : int
        Node where the outbreak starts. Must not be in immune.
    beta : float
        Transmission probability per infectious-susceptible pair per step.
    gamma : float
        Recovery probability per step.
    immune : iterable of int, optional
        Nodes that start recovered (vaccinated).

    Returns
    -------
    size : int
        Number of nodes ever infected, including the starting node.
    """
    return len(run_sir(G, index, beta, gamma, immune))

