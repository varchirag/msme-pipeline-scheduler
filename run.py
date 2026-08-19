import json
import argparse
import time
from src.scheduler import Instance, greedy_with_repair, brute_force_search, compute_penalty


def load_instance(path: str) -> Instance:
    with open(path, 'r') as f:
        data = json.load(f)
    return Instance(tasks=data['tasks'], conflicts=[tuple(x) for x in data['conflicts']],
                    resources=data['resources'], capacities=data['capacities'],
                    windows=[tuple(x) for x in data['windows']], weights=data['weights'], K=data['K'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', required=True)
    parser.add_argument('--mode', choices=['greedy', 'bruteforce'], default='greedy')
    args = parser.parse_args()
    inst = load_instance(args.input)
    start = time.time()
    if args.mode == 'greedy':
        assignment, feasible, reason, runtime_ms = greedy_with_repair(inst)
        penalty = None
        if feasible:
            penalty = compute_penalty(inst, assignment)
        out = {
            'assignment': {f'T{idx}': slot for idx, slot in assignment.items()},
            'penalty': penalty,
            'runtime_ms': runtime_ms,
            'feasible': feasible,
            'violation_reason': reason
        }
    else:
        best, bestp, runtime_ms = brute_force_search(inst)
        out = {
            'assignment': {f'T{idx}': slot for idx, slot in best.items()} if best else {},
            'penalty': bestp,
            'runtime_ms': runtime_ms,
            'feasible': best is not None,
            'violation_reason': None if best else 'no_feasible'
        }
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
