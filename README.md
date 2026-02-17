# VRP-RPD Benchmark Suite

Benchmark instances and computational results for the paper:

> **Vehicle Routing Problem with Resource-Constrained Pickup and Delivery**

---

## Problem Description

The Vehicle Routing Problem with Resource-Constrained Pickup and Delivery (VRP-RPD) is a novel vehicle routing variant where a fleet of vehicles transports finite identical resources to customer locations for autonomous processing before retrieval. Unlike classical pickup-and-delivery problems, VRP-RPD permits different vehicles to handle dropoff and pickup at the same location, creating inter-route temporal dependencies. The objective is to minimize makespan.

---

## Repository Structure

```
vrp-rpd/
├── benchmarks/                      # Problem instances
│   ├── <instance>/
│   │   ├── distance_matrix/         # Travel time matrices (.csv, .json, .txt)
│   │   └── job_times/               # Processing times per variant
│   │       ├── base/
│   │       ├── 2x/
│   │       ├── 5x/
│   │       ├── 1R10/                # 10 stochastic replicates
│   │       └── 1R20/                # 10 stochastic replicates
│
└── results/
    ├── brkga/                       # BRKGA results
    │   ├── <instance>/<variant>/    # Per-instance, per-variant solution files
    │   └── summary_all.csv          # Aggregated results table
    └── alns/                        # ALNS results
        └── <instance>/<variant>/    # Per-instance, per-variant solution files
```

---

## Benchmark Instances

14 instances derived from [TSPlib](http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/), using edge weights as travel times.

| Instance | Customers | Vehicles | Capacity |
|----------|-----------|----------|----------|
| gr17     | 17        | 3        | 5        |
| gr21     | 21        | 3        | 5        |
| gr24     | 24        | 6        | 4        |
| bays29   | 29        | 6        | 4        |
| gr48     | 48        | 6        | 4        |
| eil51    | 51        | 6        | 4        |
| berlin52 | 52        | 6        | 4        |
| kroA100  | 100       | 6        | 4        |
| eil101   | 101       | 6        | 4        |
| gr202    | 202       | 6        | 4        |
| gr431    | 431       | 6        | 4        |
| gr666    | 666       | 6        | 4        |
| rat783   | 783       | 6        | 4        |
| dsj1000  | 1000      | 6        | 4        |

Fleet configuration: instances with fewer than 24 customers use 3 vehicles with capacity 5; all others use 6 vehicles with capacity 4.

---

## Processing-Time Variants

Let `d_min` and `d_max` denote the minimum and maximum edge weights in each instance. Base processing times are sampled uniformly from `[d_min, d_max]`.

| Variant | Description |
|---------|-------------|
| `base`  | Processing times ~ Uniform[d_min, d_max] |
| `2x`    | Base times × 2 |
| `5x`    | Base times × 5 |
| `1R10`  | Base times × Uniform{1, ..., 10} — 10 instances per dataset |
| `1R20`  | Base times × Uniform{1, ..., 20} — 10 instances per dataset |

Total: **322 instances** (14 datasets × (3 deterministic + 2 × 10 stochastic)).

---

## Results

The `summary_all.csv` file contains aggregated results with the following columns:

| Column | Description |
|--------|-------------|
| `instance` | TSPlib instance name |
| `variant` | Processing-time variant |
| `job` | Stochastic replicate (blank for deterministic variants) |
| `alns_makespan` | Best makespan found by ALNS |
| `brkga_makespan` | Best makespan found by BRKGA (after ALNS warm start) |
| `improvement_pct` | BRKGA improvement over ALNS (%) |
| `time_sec` | Total wall-clock time (seconds) |
| `initial_fitness` | BRKGA initial population best (from ALNS seed) |
| `match` | Whether BRKGA matched or improved upon ALNS seed |

For stochastic variants (1R10, 1R20), the paper reports averages across the 10 replicates per dataset.

---

## Computational Environment

- Intel Xeon Platinum 8160 (2.1 GHz), 192 GB RAM
- 8× NVIDIA L40 GPUs
- ALNS and BRKGA implemented in CUDA C++ (NVCC, C++17)
- Baseline heuristics in Python 3.9 / NumPy 1.21

---

## Citation

If you use these benchmarks or results, please cite:

```
@article{vrp-rpd-2025,
  title   = {Vehicle Routing Problem with Resource-Constrained Pickup and Delivery},
  author  = {Author One and Author Two},
  journal = {arXiv preprint},
  year    = {2025}
}
```

---

## License

The benchmark distance matrices are derived from TSPlib (Reinelt, 1991). Processing-time variants and all result files are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
