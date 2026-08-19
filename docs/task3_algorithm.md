# Task 3 — Algorithm Design: Priority-Weighted Greedy with Local Repair

Name: Priority-Weighted Greedy with Local Repair

Overview
The algorithm is a polynomial-time heuristic that orders tasks by priority and urgency, places them greedily into the earliest feasible slot in their SLA window, and when blocked attempts a limited local repair by relocating a single low-priority occupant.

Pseudocode (structured)

Input: instance I = (tasks, conflicts, resources, capacities, windows, weights, K)
Output: assignment σ mapping tasks → slots or infeasible

1. Build conflict-sets cs[i] = {j | (i,j) ∈ E}  // adjacency lists for quick conflict checks
   - Justification: O(|E|) preprocessing speeds conflict queries.

2. Order tasks: order = sort tasks by key (−weight, window_end, window_start)
   - Justification: high weight (priority) tasks placed first reduces delay penalty; among ties prefer tasks with earlier deadlines to reduce infeasibility risk.

3. Initialize usage[s][k] = 0 for all slots s and dims k; assignment empty

4. For each task i in order:
     a. For s in [lo_i..hi_i] (earliest → latest):
         i. Check conflict: for any assigned j with assignment[j]==s, if j ∈ cs[i] then s is invalid
            - Justification: enforces F1 in O(deg(i)) per check using cs
        ii. Check capacity: for all k, usage[s][k] + r_i[k] ≤ C[s][k]
            - Justification: enforces F2; constant time per dimension
       iii. If both ok: assign i→s, update usage, break

     b. If not placed after scanning window, attempt local repair:
        For each s in [lo_i..hi_i]:
          - Let occupants = {j | assignment[j]==s}
          - Sort occupants by increasing weight (evict lowest priority first)
          - For each victim in occupants:
             * For s2 in victim.window excluding s: check if victim can go to s2 (conflicts, capacities when i is placed in s and victim moved to s2)
             * If both moves valid, perform victim→s2, i→s; update usage and break out
        If still not placed: report infeasible

5. After all tasks placed, return assignment

Complexity
- Sorting: O(n log n)
- For each task, scanning at most K slots and checking conflicts (deg(i) average) and d dimensions: overall O(n·K·(deg + d)). Repair attempts increase constant factor but still polynomial.

Motivation
- The algorithm directly targets P_base by prioritising heavy-weight tasks earlier.
- The earliest-slot preference reduces delay and leaves later slots for slack.
- Local repair addresses common greedy failures due to low-priority tasks blocking high-priority ones.

Rejected alternatives (two) with reasons
1. Integer programming / ILP exact solve: rejected because forbidden libraries (CPLEX/Gurobi) and exact solvers do not meet polynomial-time heuristic requirement; also would not scale to n up to 200 in practical time.
2. Simulated annealing with complex neighbourhoods: considered for better exploration but rejected because it complicates reproducibility and the assignment must reliably detect infeasibility for unit tests; a simple deterministic heuristic is easier to defend and justify.
