"""gapx_pillars3.py -- P2 atom bound restricted to q>=5 (the q<=4 residue is finite-checked).

P2': for q>=5, r>=5, and k with (1/3 - 1/(q+1)) < k/(q+1) < (2/3 + 1/(q+1)),
     max_j a(j) < 1/3.
"""
import sys, json, os, math
from fractions import Fraction
from math import comb, lgamma
sys.path.insert(0, ".")
OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def logC(n, k):
    if k < 0 or k > n: return -float('inf')
    return lgamma(n+1) - lgamma(k+1) - lgamma(n-k+1)

def max_atom_f(k, q, r):
    jm = max(0, min(r, round(k*r/(q+1))))
    return max(math.exp(logC(k-1+j, j) + logC(q-k+r-j, q-k) - logC(q+r, q))
               for j in range(max(0, jm-6), min(r, jm+6)+1))

def atom(k, j, q, r):
    return Fraction(comb(k-1+j, j)*comb(q-k+r-j, q-k), comb(q+r, q))

def max_atom_ex(k, q, r):
    jm = max(0, min(r, round(k*r/(q+1))))
    return max(atom(k, j, q, r) for j in range(max(0, jm-6), min(r, jm+6)+1))

QM, RM = 130, 130
worst = {}
for r in range(1, RM+1):
    w = 0.0; arg = None
    for q in range(5, QM+1):
        lo = 1/3 - 1/(q+1); hi = 2/3 + 1/(q+1)
        klo = max(1, int(math.floor(lo*(q+1)))); khi = min(q, int(math.ceil(hi*(q+1))))
        for k in range(klo, khi+1):
            f = k/(q+1)
            if not (lo < f < hi): continue
            mx = max_atom_f(k, q, r)
            if mx > w: w = mx; arg = (q, k)
    worst[r] = (w, arg, max_atom_ex(arg[1], arg[0], r))
print("P2' (q>=5) worst atom by r:")
bad = []
for r in range(1, 21):
    w, arg, ex = worst[r]
    print("   r=%2d worst=%.6f at (q,k)=%s  exact=%s %s" % (r, w, arg, ex, "OK" if ex < Fraction(1,3) else "FAIL"))
    if r >= 5 and ex >= Fraction(1,3): bad.append((r, str(ex), arg))
for r in (25, 30, 40, 60, 80, 130):
    w, arg, ex = worst[r]
    print("   r=%3d worst=%.6f at %s exact=%s %s" % (r, w, arg, ex, "OK" if ex < Fraction(1,3) else "FAIL"))
print("\nfailures for r>=5, q>=5:", bad)
rep["P2p"] = dict(worst={str(r): [worst[r][0], worst[r][1], str(worst[r][2])] for r in worst},
                  bad=[str(b) for b in bad], QM=QM, RM=RM)
with open(os.path.join(OUT, "gapx_pillars3.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE gapx_pillars3.json")
