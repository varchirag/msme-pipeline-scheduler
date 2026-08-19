## Task 2: Penalty design (sketch)

We extend P_base by two terms: load imbalance and GPU fragmentation.

Formally:

Let σ be assignment mapping tasks i to slot s=σ(i) (0-based).
P_base(σ) = Σ_i w_i (σ(i)+1)

Define utilization u_{s,k} = Σ_{i:σ(i)=s} r_i[k], and capacity C_{s,k}.
Imbalance = α Σ_{k=1..d} Var_{s}(u_{s,k}/C_{s,k})
Fragmentation = β Σ_{s} (C_{s,GPU} - u_{s,GPU})

P(σ) = P_base(σ) + Imbalance + Fragmentation

Rationale: Minimises delays, evens load across slots, and discourages wasted GPU.

## Task 3: Algorithm pseudocode (sketch)

Algorithm Name: Priority-Weighted Greedy with Local Repair

Pseudocode (high-level):

1. Order tasks by weight desc, window_end asc.
2. For each task in order, try earliest feasible slot in window respecting conflicts and capacities.
3. If placement fails, attempt single-victim repair: pick lowest-weight occupant in candidate slot, try to relocate it to another slot in its window; if successful, place current task.
4. If no repair succeeds, report infeasible.

Design rationale: balances priority and urgency; repair helps avoid local jams.

## Task 4: Approximation and feasibility remarks (sketch)

- Feasibility: algorithm may fail even if feasible assignment exists; no guarantee. However, with unlimited repairs and reordering it could find a feasible assignment.
- Approximation: derive loose bound comparing greedy to optimal based on worst-case weight ordering; formal proof omitted here.
