import argparse
import networkx as nx
import pandas as pd

def create_contact_network(contacts_path="data/contact_list_highschool_2012.csv",
                          metadata_path="data/metadata_highschool_2012.txt"):
    # TO-DO : Function description and parameters

    # read the contact list and metadata into pandas df
    contacts = pd.read_csv(contacts_path, sep=r"\s+", header = None,
                           names=["contact_time", "id1", "id2", "C1", "C2"])
    metadata = pd.read_csv(metadata_path, sep=r"\s+", header = None,
                           names=["id", "class", "gender"])

    # identify larger id and smaller id ("b") in each contact pair
    contacts["smaller_id"] = contacts[["id1", "id2"]].min(axis=1)
    contacts["larger_id"] = contacts[["id1", "id2"]].max(axis=1)

    # identify the number of repeated contacts for each pair
    pairs = contacts.groupby(["smaller_id", "larger_id"]).size().reset_index(name="weight")

    # initalize an undirected simple graph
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