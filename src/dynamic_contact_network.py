import argparse
import networkx as nx
import pandas as pd


def create_contact_events(contacts_path="data/contact_list_highschool_2012.csv",
                          metadata_path="data/metadata_highschool_2012.txt",
                          max_break=0):
    # TO DO - 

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

    # sort the contact snapshots by time
    contacts = contacts.sort_values(["smaller_id", "larger_id", "t"])

    # identify the time since nodes were last in contact: 
    # consecutive snapshots are 20s apart, so a non-contact time of 0
    # for a pair's first snapshot, non-contact time is NaN
    non_contact_time = contacts.groupby(["smaller_id", "larger_id"])["t"].diff() - 20

    # create new row in df to give each contact a number
    # (consecutive contacts recieve the same number)
    contacts["contact"] = (non_contact_time.isna() | (non_contact_time > max_break)).cumsum()
    
    # create new df to collapse each contacts into a single row
    events = (contacts.groupby("contact").agg(i=("smaller_id", "first"),
                                              j=("larger_id", "first"),
                                              start_time=("t", "min"),
                                              end_time=("t", "max")).reset_index(drop=True))

    # overwrite start_time for 20 s before t
    events["start_time"] = events["start_time"] - 20 
    
    # add column to df for contact duration
    events["duration"] = events["end_time"] - events["start_time"]

    # initialize an undirected simple graph
    G = nx.Graph()

    # add each student as a node with their metadata
    for student_id, student_class, student_gender in metadata.itertuples(index=False):
        G.add_node(int(student_id), student_class=student_class, student_gender=student_gender)
    
    # return network nodes and contact events df
    return G, events


def edge_changes(events):
    # TO - DO

    # create df for edges to be added (when a contact starts)
    add_edges = pd.DataFrame({"time": events["start_time"], "action": "add",
                              "i": events["i"], "j": events["j"]})

    # create df from edges to be removed (when a contact ends)
    remove_edges = pd.DataFrame({"time": events["end_time"], "action": "remove",
                                 "i": events["i"], "j": events["j"]})

    # combine dataframes so removals are first when a time is shared, and sort by time
    changes = pd.concat([remove_edges, add_edges])
    changes= changes.sort_values("time", kind="stable")

    # return df of time ordered tabled of edge changes (additions and removals)
    return changes.reset_index(drop=True)


def graph_at_time(G, events, time):
    # TO - DO

    # create a copy of graph G (nodes only)
    H = G.copy()

    # identify active contacts at the given time
    active_contacts = events[(events["start_time"] <= time) & (time < events["end_time"])]

    # add the edge for each active contact
    for i, j, start_time, end_time in active_contacts[["i", "j", "start_time",
                                                       "end_time"]].itertuples(index=False):
        H.add_edge(int(i), int(j), start_time=int(start_time), end_time=int(end_time))

    # return networkx graph at the given time
    return H

