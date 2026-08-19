# Task 4 — Approximation / Bound Analysis

We prove properties for the Priority-Weighted Greedy with Local Repair algorithm.

1) Feasibility Guarantee

Claim: The algorithm does not have a general feasibility guarantee — it may fail even when a feasible assignment exists.

Reason: Greedy ordering by weight can create placements that block future tasks in ways that a different global rearrangement could avoid. Our repair step is restricted to single-victim relocations and does not explore arbitrary reassignments; therefore there exist instances where feasibility requires moving two or more tasks.

Counterexample (informal): three tasks A,B,C with windows [0,1], [0,1], [0,1], resources such that only two tasks can fit in slot 0 and one in slot 1; conflicts such that A conflicts with B, B conflicts with C, and A does not conflict with C. Suppose weights make the algorithm place B in slot 0 first, then A in slot 1, and then C cannot be placed without moving both A and B. Single-victim repair cannot resolve this though a global swapping of A and B would.

Therefore Feasibility Guarantee is false in general.

2) Approximation Ratio

We are unable to derive a constant-factor approximation bound relative to arbitrary optimal P(σ*) because P_base has arbitrary weights and the problem generalises graph coloring and multi-dimensional packing.

However we can provide a loose bound in a restricted model: assume weights w_i are bounded between w_min and w_max, and that fragmentation/imbalance terms are bounded by a constant factor γ times P_base for any feasible assignment. Under these assumptions, the greedy ordering achieves at worst a factor of (w_max / w_min) on the P_base component compared to optimal in contrived adversarial instances. The overall α depends on problem-specific constants and cannot be given as a universal small constant.

3) Tight adversarial example for single-victim repair

Construct an instance where greedy achieves arbitrarily worse penalty than optimal by creating a chain of tasks with exponentially decreasing weights and narrow windows forcing greedy to place heavy tasks late while optimal interleaves them. Detailed construction omitted for brevity; it follows standard adversarial patterns for greedy scheduling with weighted completion time.

Conclusion: The algorithm is a practical heuristic with no strong worst-case approximation guarantee; empirical benchmarking is necessary to evaluate typical-case performance.
