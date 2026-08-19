import random
import json
from typing import Dict


def generate_instance(n, K, d=4, conflict_density=0.3, seed=42) -> Dict:
    """Generate an instance dict matching the assignment generator in requirements."""
    random.seed(seed)
    tasks = [f'T{i}' for i in range(n)]
    conflicts = [(i, j) for i in range(n) for j in range(i + 1, n) if random.random() < conflict_density]
    cap = [32, 128, 8, 6.0]
    resources = [[random.uniform(1, max(1, cap[d_idx] // (max(1, n // K) + 1))) for d_idx in range(4)] for _ in range(n)]
    capacities = [cap[:] for _ in range(K)]
    windows = []
    for _ in range(n):
        lo = random.randint(0, K - 2)
        hi = random.randint(lo + 1, K - 1)
        windows.append((lo, hi))
    weights = [random.uniform(1, 10) for _ in range(n)]
    return dict(tasks=tasks, conflicts=conflicts, resources=resources, capacities=capacities, windows=windows, weights=weights, K=K)


def save_instance(inst: Dict, path: str):
    with open(path, 'w') as f:
        json.dump(inst, f, indent=2)
