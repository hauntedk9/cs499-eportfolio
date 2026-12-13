# CS 499 Milestone Three — Algorithms and Data Structures

This is the CS 300 Advising Assistance Program selected in the user's CS 499 Module One enhancement plan.

## Contents
- `ProjectTwo_ORIGINAL.cpp` — unchanged original SNHU artifact recovered from user's saved source.
- `ProjectTwo_ENHANCED.cpp` — original BST-driven menu plus a prerequisite graph / hash index, transitive prerequisite discovery, missing prerequisite and cycle detection, and deterministic course ordering.
- `test_advising.py` — automated CLI integration tests.
- `sample_*.csv` — synthetic demonstration/test fixtures, NOT original SNHU course catalog data.

## Run
With a C++17 compiler (g++), from this directory:

```bash
g++ -std=c++17 -Wall -Wextra -pedantic ProjectTwo_ENHANCED.cpp -o advising
./advising
```

On Windows, compile with a C++17-capable IDE/compiler and run the produced executable. To exercise the sample data, select menu option 1 and enter `sample_courses.csv`, then option 4 and `CS400` to view direct/indirect prerequisites, or option 5 to see a valid course order. Use `sample_cycle.csv` or `sample_missing.csv` to see validation errors.

To execute tests:

```bash
python -m unittest discover -v
```

## Design and trade-offs
The original binary search tree remains in place for existing user-facing features. An unordered_map permits expected average O(1) indexed lookup, at the cost of additional memory and worst-case lookup degradation under pathological hashing. Graph construction is O(V+E) expected, prerequisite traversal O(V+E), and Kahn topological ordering with a priority queue O((V+E) log V) as a conservative bound (more precisely O(V+E + (V+E) log V)); the priority queue produces deterministic alphabetical output. Duplicate prerequisite edges are counted once when calculating indegrees.

## Limitations
Tests verify the command-line program with synthetic data, not the institutional course catalog. The application loads CSV using simple comma splitting, not full quoted-field CSV parsing. There are no empirical large-scale timing benchmarks included; complexity statements describe algorithmic behavior, not measured speedups.
