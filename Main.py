from itertools import accumulate
import sys
from time import perf_counter
import yaml
from localSearchN3 import localSearch
import random

class Problem:

    def __init__(self, config):
        self.config = config

        #We must read the input file to get each parametre

        with open(self.config["inputData"], "r", encoding="utf-8") as inp:
            input_lines = inp.read()
        with open(self.config["solutionFile"], "r", encoding="utf-8") as inp:
            solution_lines = inp.read()

        self.input = {}

        
        for i in input_lines.split(";"):

            line = i.strip()

            if not line or "=" not in line:
                continue

            key,value = line.split("=",1)
            key = key.strip() # some of them had a space at the end, so we remove it

            if key[0] not in ("P", "E"):
                self.input[key] = int(value.strip())
            else:
                value = list(map(int,value.strip("[] \n\r").split()))
                self.input[key[0]] = value

        self.n = self.input['N']
        self.l = self.input['L']
        self.u = self.input['U']
        self.target = self.input['T']
        self.p = [0] + list(accumulate(self.input['P']))
        self.e = [0] + list(accumulate(self.input['E']))        
        
        # self.s = [0] * self.input['N ']

        # for j in solution_lines:
        #     line = j.strip("\n").split(" ")
        #     if(len(line) > 1):
        #         first,last = list(map(int,line))
        #         first -= 1
        #         last -= 1
        #         while (first <= last):
        #             self.s[first] = 1
        #             first += 1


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

    if seed is not None:
     rng = random.Random(seed)
    else:
        rng = random.Random()

    best = None
    best_energy = float("inf")

    for i in range(iterations):
        solution = construct(problem, alpha, rng)

        if solution is None:
            continue

        solution = local_search(problem, solution)

        if solution is None:
            continue

        energy = sum(problem.energy(r) for r in solution)

        if energy < best_energy:
            best = solution
            best_energy = energy

    return best


def run(config):
    try:
        algorithm = config["solver"]
        problem = Problem(config)

        if algorithm == "Greedy":
            start = perf_counter()
            solution =  construct(problem, alpha=0.0, rng=None)
            if config["localSearch"]:
                solution = local_search(problem, solution)
            else:
                if solution is not None:
                    print("Solution found:", solution)
                
        else: #GRASP CASEa
            for seed in config["seeds"]:
                start = perf_counter()
                solution = grasp(problem, config["alpha"], config["iterations"], seed)
                end = perf_counter()-start
                print(f'Energy={sum(map(problem.energy,solution))}, Profit={sum(map(problem.profit,solution))}, Seconds={end:.6f}')

        if algorithm == "Greedy":
            end = perf_counter()-start
            print(f'Energy={sum(map(problem.energy,solution))}, Profit={sum(map(problem.profit,solution))}, Seconds={end:.6f}')
            return 0
    
    except Exception as e:
        print('Exception:', e)
        return 1


if __name__ == '__main__':

    with open("config.yaml", "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    sys.exit(run(config))