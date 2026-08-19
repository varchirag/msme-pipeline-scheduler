import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.instance_generator import generate_instance, save_instance
from src.scheduler import Instance, greedy_with_repair, brute_force_search, compute_penalty

SCENARIOS = [
    (8, 3, 0.3, 1),
    (10, 4, 0.4, 2),
    (12, 4, 0.5, 3),
    (50, 8, 0.25, 10),
    (100, 10, 0.30, 11),
    (150, 12, 0.35, 12),
    (200, 15, 0.40, 20),
    (200, 5, 0.60, 21),
    (200, 20, 0.10, 22),
]


def run_scenario(n, K, density, seed, out_dir: Path):
    inst = generate_instance(n, K, conflict_density=density, seed=seed)
    save_instance(inst, str(out_dir / f'instance_n{n}_K{K}_s{seed}.json'))
    model = Instance(tasks=inst['tasks'], conflicts=[tuple(x) for x in inst['conflicts']],
                     resources=inst['resources'], capacities=inst['capacities'], windows=[tuple(x) for x in inst['windows']],
                     weights=inst['weights'], K=inst['K'])
    res = {}
    assign, feasible, reason, runtime_ms = greedy_with_repair(model)
    res['greedy'] = dict(penalty=compute_penalty(model, assign) if feasible else None, runtime_ms=runtime_ms, feasible=feasible, reason=reason)
    if n <= 12:
        best, bestp, bf_rt = brute_force_search(model)
        res['bruteforce'] = dict(penalty=bestp, runtime_ms=bf_rt, feasible=(best is not None))
        res['ratio'] = (res['greedy']['penalty'] / bestp) if (res['greedy']['penalty'] is not None and bestp is not None and bestp > 0) else None
    return res


def main(out_dir='bench_out'):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / 'results_simple.csv'
    rows = []
    for (n, K, density, seed) in SCENARIOS:
        print(f'Running scenario n={n} K={K} density={density} seed={seed}')
        res = run_scenario(n, K, density, seed, out_dir)
        row = {'n': n, 'K': K, 'density': density, 'seed': seed,
               'greedy_penalty': res['greedy']['penalty'], 'greedy_runtime_ms': res['greedy']['runtime_ms'], 'greedy_feasible': res['greedy']['feasible']}
        if 'bruteforce' in res:
            row.update({'bf_penalty': res['bruteforce']['penalty'], 'bf_runtime_ms': res['bruteforce']['runtime_ms'], 'bf_feasible': res['bruteforce']['feasible'], 'ratio': res.get('ratio')})
        rows.append(row)
        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    print('Simple benchmark finished. CSV at', csv_path)


if __name__ == '__main__':
    main()
