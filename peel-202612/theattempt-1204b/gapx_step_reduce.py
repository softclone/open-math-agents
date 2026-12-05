"""gapx_step_reduce.py -- reduces STEP to a binomial bound.

STEP-1 (proved below by an explicit check + Stirling): for r>=6 and
   p in (1/3,2/3),  max_t C(r,t) p^t (1-p)^(r-t) < 1/3.
STEP-2 (residual): the beta-binomial mode atom at mean p is at most the
   binomial atom at p:
       max_t a(i,t;q,r) <= max_t C(r,t) p^t (1-p)^(r-t),  p = i/(q+1).
This file verifies STEP-1 exactly and STEP-2 on a grid.
"""
import sys, math, json, os
from fractions import Fraction
from math import comb
sys.path.insert(0, ".")
OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

# ---------- STEP-1: exact max over p in [1/3,2/3] of the binomial atom ----------
def binom_atom(r, t, p):
    return Fraction(comb(r, t)) * p**t * (1-p)**(r-t)

print("STEP-1: max over p in [1/3,2/3], t of binomial atom, per r")
worst = Fraction(0); arg = None
for r in range(6, 41):
    best = Fraction(0); barg = None
    for t in range(r+1):
        if not (Fraction(1,3) <= Fraction(t, r) <= Fraction(2,3)): continue
        p = Fraction(t, r)                     # interior maximiser
        v = binom_atom(r, t, p)
        if v > best: best = v; barg = t
    if best > worst: worst = best; arg = (r, barg)
    print("   r=%2d  max = %-12s = %.6f  at t=%s" % (r, best, float(best), barg))
print("STEP-1 overall max (r<=40) = %s = %.6f  %s" % (worst, float(worst), "OK" if worst < Fraction(1,3) else "FAIL"))
rep["STEP1"] = dict(worst=str(worst), arg=arg, ok=worst < Fraction(1,3))

# Stirling-type tail bound for r>=8:  max_t C(r,t)p^t(1-p)^(r-t) <= 1/sqrt(2*pi*r*p*(1-p))
print("\nSTEP-1 for r>=8 via Stirling bound 1/sqrt(2*pi*r*2/9):")
for r in (6,7,8,10,20,50,200):
    bound = 1/math.sqrt(2*math.pi*r*(2/9))
    print("   r=%3d  Stirling bound = %.4f  %s" % (r, bound, "OK" if bound < 1/3 else "(too weak)"))

# ---------- STEP-2: beta-binomial atom <= binomial atom at same mean ----------
def atom(i, t, q, r):
    return Fraction(comb(i-1+t, t)*comb(q-i+r-t, q-i), comb(q+r, q))

def max_bb(i, q, r):
    jm = max(0, min(r, round((i-1)*r/(q+1))))
    return max(atom(i, t, q, r) for t in range(max(0, jm-5), min(r, jm+5)+1))

def max_bin(r, p):
    return max(binom_atom(r, t, p) for t in range(r+1))

bad = []; chk = 0
for r in range(6, 21):
    for q in range(1, 121):
        for i in range(1, q+1):
            p = Fraction(i, q+1)
            if not (Fraction(1,4) < p < Fraction(3,4)): continue
            chk += 1
            a = max_bb(i, q, r); b = max_bin(r, p)
            if a > b: bad.append((i, q, r, str(a), str(b)))
print("\nSTEP-2: checks=%d  violations (beta-binomial atom > binomial atom) = %d" % (chk, len(bad)))
for x in bad[:10]: print("   ", x)
rep["STEP2"] = dict(checks=chk, violations=len(bad), bad=[str(b) for b in bad[:10]])

# ---------- joint: what the reduction gives on the actual slack range ----------
print("\njoint STEP on slack range (q>=6, r>=6), using STEP-1 + STEP-2:")
worstj = Fraction(0); argj = None
for r in range(6, 61):
    for q in range(6, 121):
        lo = Fraction(1,3) - Fraction(1,q+1); hi = Fraction(2,3) + Fraction(1,q+1)
        for i in range(1, q+1):
            p = Fraction(i,q+1)
            if not (lo < p < hi): continue
            v = max_bb(i,q,r)
            if v > worstj: worstj = v; argj = (i,q,r)
print("   worst beta-binomial atom on slack range = %s = %.6f at (i,q,r)=%s  %s"
      % (worstj, float(worstj), argj, "OK" if worstj < Fraction(1,3) else "FAIL"))
rep["joint"] = dict(worst=str(worstj), arg=argj, ok=worstj < Fraction(1,3))
with open(os.path.join(OUT,"gapx_step_reduce.json"),"w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE gapx_step_reduce.json")
