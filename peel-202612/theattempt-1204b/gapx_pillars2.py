"""gapx_pillars2.py -- corrected pillar verification (fast: atoms evaluated near the mode).

P1 (middle third): every block chain Q with q>=3, Q != chain2, has an element
   with E[rank(x)]/(q+1) in (1/3,2/3).
P2 (atom bound): on the realizable slack range
       (1/3 - 1/(q+1)) < k/(q+1) < (2/3 + 1/(q+1))
   the shuffle atom a(j) = C(k-1+j,j)C(q-k+r-j,q-k)/C(q+r,q) is < 1/3.
Atom is log-concave and unimodal, so it is scanned in a window around its mode.
"""
import sys, json, os, math
from fractions import Fraction
from math import comb, lgamma
sys.path.insert(0, ".")
from gapx_lib import comps_13, bc_rank_laws, bc_size

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def mean_ranks(comp):
    q = bc_size(comp); out = []
    for law in bc_rank_laws(comp):
        s = Fraction(0)
        for i in range(q):
            if law[i]: s += Fraction(law[i], 3) * (i + 1)
        out.append(s)
    return out

p1_bad = []; p1_checked = 0
for q in range(3, 26):
    for comp in comps_13(q):
        p1_checked += 1
        ms = mean_ranks(comp)
        if not any(Fraction(1, 3) < m / (q + 1) < Fraction(2, 3) for m in ms):
            p1_bad.append((q, comp, [str(m) for m in ms]))
print("P1 middle third: chains=%d violations=%d" % (p1_checked, len(p1_bad)))
for b in p1_bad[:12]: print("   ", b)
rep["P1"] = dict(checked=p1_checked, violations=len(p1_bad), bad=[str(b) for b in p1_bad[:12]])

def logC(n, k):
    if k < 0 or k > n: return -float('inf')
    return lgamma(n+1) - lgamma(k+1) - lgamma(n-k+1)

def logatom(j, k, q, r):
    return logC(k-1+j, j) + logC(q-k+r-j, q-k) - logC(q+r, q)

def max_atom_f(k, q, r):
    """max over j of a(j), float, via mode + window"""
    jm = max(0, min(r, round(k*r/(q+1))))
    best = 0.0
    for j in range(max(0, jm-6), min(r, jm+6)+1):
        v = math.exp(logatom(j, k, q, r))
        if v > best: best = v
    return best

def atom(k, j, q, r):
    return Fraction(comb(k-1+j, j)*comb(q-k+r-j, q-k), comb(q+r, q))

def max_atom_ex(k, q, r):
    jm = max(0, min(r, round(k*r/(q+1))))
    return max(atom(k, j, q, r) for j in range(max(0, jm-6), min(r, jm+6)+1))

QM, RM = 130, 130
worst = {}; viol = []
for r in range(1, RM+1):
    w = 0.0; arg = None
    for q in range(1, QM+1):
        lo = 1/3 - 1/(q+1); hi = 2/3 + 1/(q+1)
        klo = max(1, int(math.floor(lo*(q+1)))); khi = min(q, int(math.ceil(hi*(q+1))))
        for k in range(klo, khi+1):
            f = k/(q+1)
            if not (lo < f < hi): continue
            mx = max_atom_f(k, q, r)
            if mx > w: w = mx; arg = (q, k)
    worst[r] = (w, arg)
    if w >= 1/3 - 1e-12: viol.append((r, round(w, 6), arg))
print("\nP2 worst atom by r (float scan, q<=%d):" % QM)
for r in list(range(1, 13)) + [15, 20, 30, 60, 130]:
    print("   r=%3d  worst=%.6f at (q,k)=%s" % (r, worst[r][0], worst[r][1]))
print("P2 r's with worst >= 1/3:", [v[0] for v in viol])
for v in viol[:10]: print("    ", v)
print("\nexact values at scan-worst points:")
for r in list(range(1, 13)) + [15, 20, 30, 60, 130]:
    w, (q, k) = worst[r]
    ex = max_atom_ex(k, q, r)
    print("   r=%3d (q,k)=(%d,%d): exact=%s=%.6f %s" %
          (r, q, k, ex, float(ex), "OK" if ex < Fraction(1,3) else "VIOLATION"))
rep["P2"] = dict(worst={str(r): [worst[r][0], worst[r][1]] for r in worst},
                 viol=[str(v) for v in viol], QM=QM, RM=RM)
with open(os.path.join(OUT, "gapx_pillars2.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE gapx_pillars2.json")
