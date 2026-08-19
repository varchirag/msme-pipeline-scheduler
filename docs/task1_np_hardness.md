# Task 1 — NP-Hardness Proof (reduction from Graph K-Coloring)

Claim: The MSME Pipeline Scheduling decision problem (does a feasible assignment exist?) is NP-Complete. We reduce from Graph K-Coloring.

Instance of Graph K-Coloring: given graph G=(V,E) and integer K, decide whether vertices can be colored with K colors so that adjacent vertices have different colors.

Construction (polynomial-time): Given (G,K) with |V|=n, create an instance I of MSME Scheduling as follows.

- Tasks: For each vertex v_i ∈ V create a task t_i.
- Slots: Create K slots indexed 0..K-1 (one slot per color).
- Conflicts: For each edge (v_i,v_j)∈E add conflict (t_i, t_j). This enforces that adjacent vertices cannot occupy same slot.
- Resources & Capacities: pick d=4 resource dimensions. Set every task resource vector r(t_i) = [1,1,1,1]. Set each slot capacity C(s) = [n, n, n, n] (i.e., large enough so capacities never bind). Thus F2 is trivially satisfied for any assignment.
- SLA windows: For every task t_i set window τ(t_i) = [0, K-1] (full range). Thus F3 is trivially satisfied.
- Weights: arbitrary positive weights (e.g., 1).

Feasibility preservation (⇒): If G is K-colorable, assign each vertex v_i color c∈{0..K-1}; map task t_i → slot c. Since adjacent vertices have different colors, no conflicting tasks share a slot, F1 holds. Capacities and windows are satisfied by construction, so the assignment is feasible.

Completeness (⇐): If the scheduling instance has a feasible assignment σ mapping each t_i to slot s∈{0..K-1}, then define coloring c(v_i)=σ(t_i). F1 ensures adjacent tasks were assigned to different slots, therefore adjacent vertices have different colors; thus G is K-colorable.

Complexity: The construction takes O(n + |E|) time and creates an instance of size polynomial in |G|. Therefore MSME Scheduling is NP-hard. Membership in NP is straightforward: given an assignment σ, we can verify F1-F3 and compute P(σ) in polynomial time.

Remarks on the three constraint families: The reduction embeds Graph Coloring into the conflict constraint family directly. Resource capacity and SLA windows are present in the constructed instance but set to neutral values so they do not block feasible colorings — this ensures the reduction simultaneously addresses all three families by producing an instance where all three types of constraints exist and must be considered during verification. A different reduction could make capacities or windows non-trivial (e.g., force temporal grouping or resource-based gadgets), but the above suffices to show NP-hardness since the decision version is still at least as hard as graph coloring.
