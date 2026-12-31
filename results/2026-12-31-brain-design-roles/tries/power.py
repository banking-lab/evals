"""How often would the planned comparison show a real difference? Imagined trials with independent faults. Usage: power.py"""
import random
from math import comb
random.seed(1); N = 20000
def chance(b, c): n = b + c; return min(1, 2 * sum(comb(n, k) for k in range(max(b, c), n + 1)) / 2 ** n) if n else 1
for faults in (18, 36):
    for plain, roles in ((.5, .8), (.5, .9), (.6, .8)):
        hits = 0
        for _ in range(N):
            pairs = [(random.random() < plain, random.random() < roles) for _ in range(faults)]
            b, c = sum(r and not p for p, r in pairs), sum(p and not r for p, r in pairs); hits += b > c and chance(b, c) <= .05
        print(faults, "faults | plain", plain, "| roles", roles, "| shown in", round(hits / N, 2))
