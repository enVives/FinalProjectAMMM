"""Greedy, greedy + local search and GRASP for machine scheduling."""
import argparse
import random
from itertools import accumulate
from pathlib import Path
from time import perf_counter
from checker import parse_input_file


class Problem:
    def __init__(self, filename):
        self.n, self.l, self.u, self.target, p, e = parse_input_file(filename)
        if not (1 <= self.l <= self.u <= self.n and len(p) == len(e) == self.n):
            raise ValueError('Invalid instance dimensions')
        self.p = [0] + list(accumulate(p))
        self.e = [0] + list(accumulate(e))

    def profit(self, run):
        a, b = run
        return self.p[b] - self.p[a-1]

    def energy(self, run):
        a, b = run
        return self.e[b] - self.e[a-1]

    def feasible(self, runs):
        prev = -1
        for a, b in runs:
            if not (1 <= a <= b <= self.n and self.l <= b-a+1 <= self.u and a >= prev+2):
                return False
            prev = b
        return sum(map(self.profit, runs)) >= self.target

    def candidates(self, runs):
        # A new run must leave at least one OFF period between runs.
        lo = 1
        for a, b in [*runs, (self.n+2, self.n+2)]:
            hi = a-2
            for start in range(lo, hi-self.l+2):
                for end in range(start+self.l-1, min(hi, start+self.u-1)+1):
                    yield start, end
            lo = b+2


def construct(problem, alpha=0.0, rng=None):
    runs = []
    profit = 0
    while profit < problem.target:
        scored = []
        moves = [(run, None) for run in problem.candidates(runs)]
        for k, (a, b) in enumerate(runs):
            lo = runs[k-1][1]+2 if k else 1
            hi = runs[k+1][0]-2 if k+1 < len(runs) else problem.n
            if b-a+1 < problem.u:
                if a > lo:
                    moves.append(((a-1,b), k))
                if b < hi:
                    moves.append(((a,b+1), k))
        for run, k in moves:
            old = runs[k] if k is not None else None
            gain = problem.profit(run) - (problem.profit(old) if old else 0)
            cost = problem.energy(run) - (problem.energy(old) if old else 0)
            if gain > 0:
                score = cost / min(gain, problem.target-profit)
                scored.append((score, -gain, run, k if k is not None else -1))
        if not scored:
            return None  # construction failed, not proof of infeasibility
        if rng is None:
            _, negative_gain, chosen, k = min(scored)
        else:
            low = min(s[0] for s in scored)
            high = max(s[0] for s in scored)
            limit = low + alpha*(high-low)
            _, negative_gain, chosen, k = rng.choice([s for s in scored if s[0] <= limit])
        if k >= 0:
            runs[k] = chosen
        else:
            runs.append(chosen)
        runs.sort()
        profit -= negative_gain
    return runs


def neighbors(problem, runs):
    for i, (a, b) in enumerate(runs):
        rest = runs[:i] + runs[i+1:]
        yield rest  # delete a run
        for replacement in [(a+1,b), (a,b-1), (a-1,b-1), (a+1,b+1)]:
            yield sorted(rest + [replacement])  # shrink or shift
    for i in range(len(runs)-1):
        # merge adjacent runs (including their intervening OFF gap)
        a, b = runs[i][0], runs[i+1][1]
        for length in range(problem.l, min(problem.u, b-a+1)+1):
            yield runs[:i] + [(a,a+length-1)] + runs[i+2:]
            yield runs[:i] + [(b-length+1,b)] + runs[i+2:]


def local_search(problem, runs):
    if runs is None:
        return None
    while True:
        best = runs
        best_cost = sum(map(problem.energy, runs))
        for candidate in neighbors(problem, runs):
            if problem.feasible(candidate):
                cost = sum(map(problem.energy, candidate))
                if cost < best_cost:
                    best, best_cost = candidate, cost
        if best == runs:
            return runs
        runs = best


def grasp(problem, alpha, iterations, seed):
    rng = random.Random(seed)
    best = None
    for _ in range(iterations):
        runs = local_search(problem, construct(problem, alpha, rng))
        if runs is not None and (best is None or sum(map(problem.energy,runs)) < sum(map(problem.energy,best))):
            best = runs
    return best


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('output')
    parser.add_argument('--method', choices=['greedy','ls','grasp'], default='greedy')
    parser.add_argument('--alpha', type=float, default=0.3)
    parser.add_argument('--iterations', type=int, default=100)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if not 0 <= args.alpha <= 1 or args.iterations < 1:
        parser.error('alpha must be in [0,1] and iterations must be positive')
    problem = Problem(args.input)
    start = perf_counter()
    if args.method == 'grasp':
        runs = grasp(problem, args.alpha, args.iterations, args.seed)
    else:
        runs = construct(problem)
        if args.method == 'ls':
            runs = local_search(problem, runs)
    elapsed = perf_counter()-start
    if runs is None:
        print('No feasible schedule found by this heuristic; no output written.')
        return 2
    if not problem.feasible(runs):
        raise RuntimeError('Internal feasibility check failed')
    Path(args.output).write_text(''.join(f'{a} {b}\n' for a,b in runs), encoding='utf-8')
    print(f'Energy={sum(map(problem.energy,runs))}, Profit={sum(map(problem.profit,runs))}, Seconds={elapsed:.6f}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
