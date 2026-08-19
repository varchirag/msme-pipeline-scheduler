import pytest
from src.scheduler import Instance, greedy_with_repair, brute_force_search, validate_assignment, compute_penalty


def make_instance(tasks, conflicts, resources, capacities, windows, weights, K):
    return Instance(tasks=tasks, conflicts=conflicts, resources=resources, capacities=capacities, windows=windows, weights=weights, K=K)


def test_single_task():
    inst = make_instance(tasks=['T0'], conflicts=[], resources=[[1,1,0,0]], capacities=[[32,128,8,6.0]], windows=[(0,0)], weights=[1.0], K=1)
    assign, feasible, reason, rt = greedy_with_repair(inst)
    assert feasible
    assert assign[0] == 0


def test_zero_capacity_slot():
    # slot 0 has zero capacity, task window only includes slot 0 -> infeasible
    inst = make_instance(tasks=['T0'], conflicts=[], resources=[[1,1,0,0]], capacities=[[0,0,0,0]], windows=[(0,0)], weights=[1.0], K=1)
    assign, feasible, reason, rt = greedy_with_repair(inst)
    assert not feasible


def test_all_conflict_graph():
    # 3 tasks, K=2 but conflict graph complete -> chromatic number 3 > K => infeasible
    tasks = ['T0','T1','T2']
    conflicts = [(0,1),(0,2),(1,2)]
    resources = [[1,1,0,0]]*3
    capacities = [[32,128,8,6.0]]*2
    windows = [(0,1)]*3
    weights = [1.0,1.0,1.0]
    inst = make_instance(tasks, conflicts, resources, capacities, windows, weights, K=2)
    assign, feasible, reason, rt = greedy_with_repair(inst)
    assert not feasible


def test_tight_sla_windows():
    # two tasks both only allowed in slot 0 but conflict => infeasible
    tasks = ['T0','T1']
    conflicts = [(0,1)]
    resources = [[1,1,0,0]]*2
    capacities = [[32,128,8,6.0]]*1
    windows = [(0,0),(0,0)]
    weights = [1.0,1.0]
    inst = make_instance(tasks, conflicts, resources, capacities, windows, weights, K=1)
    assign, feasible, reason, rt = greedy_with_repair(inst)
    assert not feasible
