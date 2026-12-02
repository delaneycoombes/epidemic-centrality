import argparse
import networkx as nx
import pandas as pd

def create_contact_network(contacts_path="data/contact_list_highschool_2012.csv",
                          metadata_path="data/metadata_highschool_2012.txt"):
    """Create a static weighted simple contact network for the students in the "High school
       dynamic networks" data from SocioPatterns retrieved from Marseilles, France in 2012.

    Parameters
    ----------
    contacts_path : str
        Path to datafile of contact list with columns t, i, j, Ci, Cj. Each row is one 20-second
        interval [t - 20s, t] in which students i and j were in contact.
    metadata_path : str
        Path to datafile of metadata with columns i, Ci, Gi (student ID, class, gender).

    Returns
    -------
    G : networkx.Graph
        Nodes are students (with class and gender). An edge joins two students who were in 
        contact at least once. Edge attribute:
            weight = number of distinct 20-second intervals in contact,
    """

    # read the contact list and metadata into pandas df
    
    # in the contact data file, i and j are the anonymous IDs of the people in contact,
    # Ci and Cj are their classes, and contact was active for [t - 20s, t]
    contacts = pd.read_csv(contacts_path, sep=r"\s+", header = None,
                           names=["t", "i", "j", "Ci", "Cj"])

    # in the metadata data file, i is the person's ID, Ci is their class, and Gi is their
    # gender
    metadata = pd.read_csv(metadata_path, sep=r"\s+", header = None,
                           names=["i", "Ci", "Gi"])
    
    # identify larger id and smaller id in each contact pair
    contacts["smaller_id"] = contacts[["i", "j"]].min(axis=1)
    contacts["larger_id"] = contacts[["i", "j"]].max(axis=1)

    # identify the number of repeated contacts for each pair
    pairs = contacts.groupby(["smaller_id", "larger_id"]).size().reset_index(name="weight")

    # initialize an undirected simple graph
    G = nx.Graph()

    # add each student as a node with their metadata
    for student_id, student_class, student_gender in metadata.itertuples(index=False):
        G.add_node(int(student_id), student_class=student_class, student_gender=student_gender)

    # add edges for contacts with weight for repeated contacts
    for smaller_id, larger_id, weight in pairs.itertuples(index=False):
        G.add_edge(int(smaller_id), int(larger_id), weight=int(weight))
    
    # return contact network
    return G

# code that only runs when this file is directly executed
if __name__=="__main__":
    # create command line reader for data sets
    parser = argparse.ArgumentParser()
    parser.add_argument("--contacts",
                        default="data/contact_list_highschool_2012.csv",
                        help="SocioPatterns 2012 contact list")
    parser.add_argument("--metadata",
                        default="data/metadata_highschool_2012.txt",
                        help="SocioPatterns 2012 metadata")
    args = parser.parse_args()

    # Create network and print network info
    G = create_contact_network(args.contacts, args.metadata)
    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    print("Connected:", nx.is_connected(G))