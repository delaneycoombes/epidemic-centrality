# Epidemic Centrality

Can a node's centrality predict the size of outbreaks that start from that node? This project simulates SIR outbreaks on the SocioPatterns High School Dynamic Contact Network from 2012, then compares the outbreak size of an infectious disease with three centrality measurements, and tests whether targeted vaccination of well-positioned students reduces the outbreaks.


## Data

SocioPatterns High School Dynamic Contact networks, 2012:
Data obtained in Marseilles, France in November of 2012. The study consisted of 180 students from 5 classes for a duration of 7 days.
https://sociopatterns.org/datasets/high-school-dynamic-contact-networks/

- `data/contact_list_highschool_2012.csv`: tab-separated, no header,
  columns `t i j Ci Cj`. Each row is a 20-second interval [t - 20s, t] in
  which students i and j were in contact (45,047 rows).
- `data/metadata_highschool_2012.txt`: tab-separated, no header,
  columns `i Ci Gi` (student ID, class, gender) for 180 students.


## Networks

- **Static network** (`contact_network.py`): students are nodes (with class and
  gender); an edge joins two students who were ever in contact. Edge weight is
  the number of 20-second intervals together. Mean degree is 24.7. This network
  is used for centralities and simulations.
- **Dynamic network** (`dynamic_contact_network.py`): consecutive snapshots of a
  pair are merged into contact events with a start and end time (19,774
  events). Edges are added and removed over time. Used for the animation.


## Code

| File | Purpose |
|---|---|
| `src/contact_network.py` | builds the static weighted contact network |
| `src/dynamic_contact_network.py` | builds the dynamic contact network through contact events, edge changes, snapshots over time |
| `src/centrality.py` | degree, harmonic, and eigenvector centrality |
| `src/sir.py` | one SIR outbreak, with optional immune (vaccinated) nodes |
| `src/calibrate.py` |  beta calibration, also available via `--calibrate` |
| `src/vaccination.py` | targeted vaccination study of multiple strategies|
| `src/run_simulation.py` | runs the full pipeline and makes all results and figures |
| `src/make_figures.py` | all figures |


## How to run

Run everything for the project from the repository root.

```bash
python src/run_simulation.py               # all results and figures (beta = 0.06)
python src/run_simulation.py --calibrate   # also print the beta calibration table
```

Each file can also be run alone 
(for example `python src/vaccination.py` or `python src/calibrate.py`).


## Model and parameters

- The SIR model is implemented on the static network. For each step, an infected student infects all susceptible neighbor with a probability of beta and they recover with a probability of gamma. In this network the edge weights are not considered.
- gamma = 1 is a chosen parameter for the scope of this network so students are only infectious for one time step
- beta = 0.06, chosen through the calibration file. This was determine so a random infected individual affects about 1/3 of the network
- 200 outbreaks are simulation from each of the 180 students to get a large set of data to compare results between
- A large outbreak is defined as one that infects more than 10% of the students in the network.
- Random seed 1.


## Results

All outputs are written to 'results/' and 'figures/'.


### Centrality vs. outbreak size

![Centrality vs outbreak size](figures/centrality_vs_outbreak.png)

Spearman correlation with mean outbreak size: degree 0.96, harmonic 0.94,
eigenvector 0.96. Mean outbreak size ranges from about 7 to 87 students
depending on the starting student. The three centralities are correlated with
each other (0.91 to 0.97), so they are nearly interchangeable and no measure is
clearly best.

### Targeted vaccination

![Vaccination](figures/vaccination.png)

Mean outbreak size when k students are vaccinated before the outbreak, which
starts at a random unvaccinated student (2,000 outbreaks per strategy and k):

| k | degree | harmonic | eigenvector | strength | random | lowest degree |
|---|---|---|---|---|---|---|
| 0 | 58.8 | 59.5 | 59.3 | 57.0 | 59.4 | 58.9 |
| 10 | 29.7 | 29.7 | 32.7 | 35.7 | 46.2 | 59.1 |
| 20 | 14.5 | 14.8 | 14.8 | 21.6 | 35.1 | 57.2 |
| 30 | 7.5 | 7.5 | 8.1 | 12.9 | 26.2 | 53.8 |

Vaccinating about 20 well-connected students (11% of the school) reduces the
mean outbreak from about 59 to about 14, compared with about 35 for random
vaccination. Degree, harmonic, and eigenvector perform about equally. Strength
(total contact time) is worse because the SIR ignores edge weights. Vaccinating
the least-connected students (a negative control) barely helps. All strategies
agree at k = 0, as expected.

### Network figures

![Contact network](figures/contact_network.png)

`figures/contact_network.gif` animates the dynamic network in 15-minute windows.

## Limitations

- One limited dataset
- Static aggregated network: contact timing is ignored in the SIR.
- Edge weights are ignored in the SIR and the centralities.
- Vaccination is perfect.
- Differences among degree, harmonic, and eigenvector are within simulation
  noise.

## Reproducibility

All results come from `python src/run_simulation.py` with the default
parameters and seed 1.

