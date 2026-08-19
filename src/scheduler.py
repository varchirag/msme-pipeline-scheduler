from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
import time
import math


@dataclass
class Instance:
    tasks: List[str]
    conflicts: List[Tuple[int, int]]
    resources: List[List[float]]
    capacities: List[List[float]]
    windows: List[Tuple[int, int]]
    weights: List[float]
    K: int


def build_conflict_sets(n: int, edges: List[Tuple[int, int]]):
    cs = [set() for _ in range(n)]
    for i, j in edges:
        cs[i].add(j)
        cs[j].add(i)
    return cs


def validate_assignment(inst: Instance, assignment: Dict[int, int]) -> Tuple[bool, Optional[str]]:
    """Validate assignment against F1,F2,F3. Returns (feasible, reason)."""
    n = len(inst.tasks)
    # F3: SLA windows
    for i in range(n):
        if i not in assignment:
            return False, f"task_{i}_unassigned"
        s = assignment[i]
        lo, hi = inst.windows[i]
        if not (lo <= s <= hi):
            return False, f"SLA_violation_task_{i}"
    # F1: conflicts
    cs = build_conflict_sets(n, inst.conflicts)
    slot_to_tasks = {s: [] for s in range(inst.K)}
    for i, s in assignment.items():
        slot_to_tasks[s].append(i)
    for s, tasks in slot_to_tasks.items():
        for i in tasks:
            for j in cs[i]:
                if j in tasks:
                    return False, f"conflict_{i}_{j}_in_slot_{s}"
    # F2: capacities
    d = len(inst.capacities[0])
    for s in range(inst.K):
        usage = [0.0] * d
        for i in slot_to_tasks.get(s, []):
            for k in range(d):
                usage[k] += inst.resources[i][k]
        for k in range(d):
            if usage[k] - 1e-9 > inst.capacities[s][k]:
                return False, f"capacity_exceeded_slot_{s}_dim_{k}"
    return True, None


def compute_penalty(inst: Instance, assignment: Dict[int, int], alpha: float = 1.0, beta: float = 0.5) -> float:
    """Compute penalty P(σ) = P_base + imbalance + GPU fragmentation.

    - P_base = sum_i w_i * (slot_index+1)
    - imbalance: sum over resource dims of variance of slot utilizations
    - fragmentation: sum over slots of leftover GPU capacity (we penalize unused GPU)

    This function is polynomial-time and monotonic: increasing delays and imbalance increase penalty.
    """
    n = len(inst.tasks)
    K = inst.K
    d = len(inst.capacities[0])
    # base
    P_base = 0.0
    for i in range(n):
        s = assignment[i]
        P_base += inst.weights[i] * (s + 1)
    # compute utilizations per slot per dim
    util = [[0.0] * d for _ in range(K)]
    for i in range(n):
        s = assignment[i]
        for k in range(d):
            util[s][k] += inst.resources[i][k]
    # imbalance term: sum_k variance across slots of usage_k / capacity_k
    imbalance = 0.0
    for k in range(d):
        vals = []
        for s in range(K):
            cap = inst.capacities[s][k]
            if cap <= 0:
                vals.append(0.0)
            else:
                vals.append(util[s][k] / cap)
        mean = sum(vals) / K
        var = sum((v - mean) ** 2 for v in vals) / K
        imbalance += var
    imbalance *= alpha
    # fragmentation on GPU dimension (assume GPU is index 2)
    gpu_dim = 2 if d > 2 else 0
    fragmentation = 0.0
    for s in range(K):
        remaining = inst.capacities[s][gpu_dim] - util[s][gpu_dim]
        fragmentation += remaining
    fragmentation *= beta
    return P_base + imbalance + fragmentation


def greedy_with_repair(inst: Instance, time_limit_ms: int = 5000) -> Tuple[Dict[int, int], bool, Optional[str], float]:
    """Attempt to find feasible assignment with greedy heuristic + local repair.

    Strategy:
    - Order tasks by (weight desc, window_end asc) to prioritise heavy-weight urgent tasks
    - For each task, try earliest slot in its window that respects conflicts and capacity
    - If placement fails, attempt limited local repair by evicting lowest-weight task in candidate slot
      and relocating it elsewhere (single-step repair). If still fails, return infeasible.

    Returns: (assignment, feasible, violation_reason, runtime_ms)
    """
    start = time.time()
    n = len(inst.tasks)
    cs = build_conflict_sets(n, inst.conflicts)
    # order tasks
    order = sorted(range(n), key=lambda i: (-inst.weights[i], inst.windows[i][1], inst.windows[i][0]))
    assignment: Dict[int, int] = {}
    # track slot usages
    d = len(inst.capacities[0])
    usage = [[0.0] * d for _ in range(inst.K)]

    def can_place(i: int, s: int) -> bool:
        # window
        lo, hi = inst.windows[i]
        if not (lo <= s <= hi):
            return False
        # conflict
        for j in assignment:
            if assignment[j] == s and j in cs[i]:
                return False
        # capacity
        for k in range(d):
            if usage[s][k] + inst.resources[i][k] - 1e-9 > inst.capacities[s][k]:
                return False
        return True

    for i in order:
        placed = False
        lo, hi = inst.windows[i]
        for s in range(lo, hi + 1):
            if can_place(i, s):
                assignment[i] = s
                for k in range(d):
                    usage[s][k] += inst.resources[i][k]
                placed = True
                break
        if not placed:
            # attempt repair: for each slot in window, try evicting one lowest-priority task
            for s in range(lo, hi + 1):
                # find conflicting or capacity-violating tasks to evict
                # consider tasks currently in s
                occupants = [j for j in assignment if assignment[j] == s]
                # sort occupants by weight ascending (evict low weight first)
                occupants.sort(key=lambda j: inst.weights[j])
                evicted = False
                for victim in occupants:
                    # try to move victim to another slot in its window
                    for s2 in range(inst.windows[victim][0], inst.windows[victim][1] + 1):
                        if s2 == s:
                            continue
                        # temporarily remove victim
                        # check if i fits in s and victim fits in s2
                        # simulate
                        ok_i = True
                        # check conflicts for i in s
                        for j in assignment:
                            if j != victim and assignment[j] == s and j in cs[i]:
                                ok_i = False
                                break
                        if not ok_i:
                            continue
                        # check capacity if we remove victim and add i
                        cap_ok = True
                        for k in range(d):
                            new_usage_s = usage[s][k] - inst.resources[victim][k] + inst.resources[i][k]
                            new_usage_s2 = usage[s2][k] + inst.resources[victim][k]
                            if new_usage_s - 1e-9 > inst.capacities[s][k] or new_usage_s2 - 1e-9 > inst.capacities[s2][k]:
                                cap_ok = False
                                break
                        if not cap_ok:
                            continue
                        # check conflicts for victim in s2
                        conflict_v = False
                        for j in assignment:
                            if j != victim and assignment[j] == s2 and j in cs[victim]:
                                conflict_v = True
                                break
                        if conflict_v:
                            continue
                        # perform move
                        assignment[victim] = s2
                        assignment[i] = s
                        for k in range(d):
                            usage[s][k] = usage[s][k] - inst.resources[victim][k] + inst.resources[i][k]
                            usage[s2][k] = usage[s2][k] + inst.resources[victim][k]
                        evicted = True
                        break
                    if evicted:
                        break
                if evicted:
                    placed = True
                    break
        if not placed:
            feasible, reason = validate_assignment(inst, assignment)
            runtime_ms = int((time.time() - start) * 1000)
            return assignment, False, reason or f"unable_to_place_task_{i}", runtime_ms
        if int((time.time() - start) * 1000) > time_limit_ms:
            runtime_ms = int((time.time() - start) * 1000)
            return assignment, False, "time_limit_exceeded", runtime_ms

    feasible, reason = validate_assignment(inst, assignment)
    runtime_ms = int((time.time() - start) * 1000)
    return assignment, feasible, reason, runtime_ms


def brute_force_search(inst: Instance, time_limit_ms: int = 20000) -> Tuple[Optional[Dict[int, int]], Optional[float], int]:
    """Brute-force search for small n to find optimal assignment by penalty.

    Only intended for n <= 12.
    Returns (best_assignment, best_penalty, runtime_ms)
    """
    start = time.time()
    n = len(inst.tasks)
    K = inst.K
    best = None
    best_p = float('inf')
    cs = build_conflict_sets(n, inst.conflicts)
    d = len(inst.capacities[0])

    # precompute domain per task
    domains = [list(range(lo, hi + 1)) for (lo, hi) in inst.windows]

    assignment = [None] * n

    slot_usage = [[0.0] * d for _ in range(K)]

    def backtrack(i: int):
        nonlocal best, best_p
        if int((time.time() - start) * 1000) > time_limit_ms:
            return
        if i == n:
            assign_map = {idx: assignment[idx] for idx in range(n)}
            feasible, _ = validate_assignment(inst, assign_map)
            if not feasible:
                return
            p = compute_penalty(inst, assign_map)
            if p < best_p:
                best_p = p
                best = assign_map.copy()
            return
        for s in domains[i]:
            # quick conflict check
            conflict = False
            for j in range(i):
                if assignment[j] == s and j in cs[i]:
                    conflict = True
                    break
            if conflict:
                continue
            # capacity
            cap_ok = True
            for k in range(d):
                if slot_usage[s][k] + inst.resources[i][k] - 1e-9 > inst.capacities[s][k]:
                    cap_ok = False
                    break
            if not cap_ok:
                continue
            # place
            assignment[i] = s
            for k in range(d):
                slot_usage[s][k] += inst.resources[i][k]
            backtrack(i + 1)
            for k in range(d):
                slot_usage[s][k] -= inst.resources[i][k]
            assignment[i] = None

    backtrack(0)
    runtime_ms = int((time.time() - start) * 1000)
    return best, (best_p if best is not None else None), runtime_ms
