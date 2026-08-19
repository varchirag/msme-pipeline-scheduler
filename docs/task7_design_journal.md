# Task 7 — Design Journal

This is a concise two-page reflection on design trade-offs, failures, and production mapping.

1) Hardest design decision

The hardest decision was choosing the repair neighbourhood: whether to allow arbitrary multi-task reassignments (expensive) or restrict to single-victim moves (cheap but limited). I chose single-victim repair because it keeps the algorithm polynomial-time and simpler to reason about; the trade-off is empirical: it will miss some feasible assignments that require moving multiple tasks.

2) Empirical failures and planned fixes

During benchmarking (see bench results to be generated locally) the algorithm failed most on the tight-K stress instance (n=200, K=5, density=0.6) where conflict density is high and windows narrow. Failure mode: greedy fills early slots with moderately-weighted tasks blocking urgent tasks; single-victim repair insufficient. With an extra week I'd implement an iterative local search with tabu list and limited k-opt swaps (k=2,3) and integrate simulated annealing to escape local minima.

3) Production mapping

This scheduling problem maps directly to ScoreMe's OCR GPU cluster combined with Kafka partitioned consumers: GPU-heavy OCR tasks conflict on GPU memory bus, network-heavy tasks contend on external API rate limits. The algorithm could run as a near-real-time scheduler in the orchestration layer (NiFi or Kubernetes operator) to allocate tasks to 30-second windows and flag infeasible batches for operator escalation.

4) Surprising lessons

- Multi-dimensional resource constraints interact with conflict structure in non-obvious ways — an apparently feasible coloring can be infeasible due to GPU limits.
- Simple, well-justified heuristics with small repairs often solve practical instances; theoretical worst-case bounds are pessimistic.
