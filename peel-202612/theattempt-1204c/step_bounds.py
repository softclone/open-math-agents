"""step_bounds.py -- tightness of the analytic bounds for the extreme atoms.

For q>=5, r>=6, i in the slack range:
  E0:  a(i,0) = prod_{j=1..r}(1 - i/(q+j))
       bound  log a(i,0) <= -i h - (i^2/2) g,  h=H_{q+r}-H_q, g=sum 1/(q+j)^2
  E1:  a(i,1) = a(i,0) * i r/(q-i+r) = [i r/(q+r)] prod_{j=1..r-1}(1-i/(q+j))
       bound  log a(i,1) <= log(i r/(q+r)) - i h' - (i^2/2) g',  h'=H_{q+r-1}-H_q
All bounds are rigorous (log(1-x) <= -x-x^2/2, x in [0,1)).
Everything printed is computed in code (GP841).
"""
import json, math, os, sys
from fractions import Fraction
from math import comb, log

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def atom(i, t, q, r):
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1)
    hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def H(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))

def bound0(i, q, r):
    h = float(H(q + r) - H(q))
    g = sum(1.0 / (q + j) ** 2 for j in range(1, r + 1))
    return -i * h - 0.5 * i * i * g

def bound1(i, q, r):
    h = float(H(q + r - 1) - H(q))
    g = sum(1.0 / (q + j) ** 2 for j in range(1, r))
    return log(i * r / (q + r)) - i * h - 0.5 * i * i * g

# ---- E0 landscape: worst of bound0 over i in slack, per (q,r)
print("E0 (t=0): worst  log-bound  over i in slack   [-ln3 = %.5f]" % -log(3))
worst0 = (-9e9, None)
for r in range(6, 41):
    for q in range(5, 121):
        for i in slack(q):
            v = bound0(i, q, r)
            if v > worst0[0]:
                worst0 = (v, (q, i, r))
print("   worst log-bound E0 = %.6f at (q,i,r)=%s   -> margin to ln3 = %.4f"
      % (worst0[0], worst0[1], -log(3) - worst0[0]))
rep["E0_log_bound_worst"] = dict(value=worst0[0], arg=worst0[1], neg_ln3=-log(3))

# per-r worst at fixed r (to see monotonicity in r)
print("   worst E0 log-bound per r (q<=120):")
row = []
for r in range(6, 16):
    w = (-9e9, None)
    for q in range(5, 121):
        for i in slack(q):
            v = bound0(i, q, r)
            if v > w[0]:
                w = (v, (q, i))
    row.append((r, round(w[0], 5), w[1]))
    print("     r=%2d  %.5f  at (q,i)=%s" % (r, w[0], w[1]))
rep["E0_per_r"] = row

# ---- E1 landscape
print("\nE1 (t=1): worst log-bound over i in slack")
worst1 = (-9e9, None)
for r in range(6, 41):
    for q in range(5, 121):
        for i in slack(q):
            v = bound1(i, q, r)
            if v > worst1[0]:
                worst1 = (v, (q, i, r))
print("   worst log-bound E1 = %.6f at (q,i,r)=%s  (exp = %.4f)  margin=%.4f"
      % (worst1[0], worst1[1], math.exp(worst1[0]), -log(3) - worst1[0]))
rep["E1_log_bound_worst"] = dict(value=worst1[0], arg=worst1[1],
                                 exp=math.exp(worst1[0]), neg_ln3=-log(3))
row = []
for r in range(6, 16):
    w = (-9e9, None)
    for q in range(5, 121):
        for i in slack(q):
            v = bound1(i, q, r)
            if v > w[0]:
                w = (v, (q, i))
    row.append((r, round(w[0], 5), w[1]))
    print("     r=%2d  %.5f (exp %.4f) at (q,i)=%s" % (r, w[0], math.exp(w[0]), w[1]))
rep["E1_per_r"] = row

# ---- which i attains the bound?  check whether the max over i is at i_min
print("\nE1: is the max over i attained at i_min?  (q<=120, r=6..20)")
bad = []
for r in range(6, 21):
    for q in range(5, 121):
        ii = slack(q)
        vb = [(bound1(i, q, r), i) for i in ii]
        mx = max(vb)
        if mx[1] != ii[0]:
            bad.append((q, r, mx[1], ii[0], round(mx[0] - [v for v, i in vb if i == ii[0]][0], 6)))
print("   deviations:", len(bad), bad[:8])
rep["E1_argmax_not_imin"] = bad[:20]

# ---- true atom vs bound, at the worst spots (exact fractions)
print("\ntrue vs bound at the E0/E1 worst spots:")
for (q, i, r) in [worst0[1], worst1[1]]:
    a0 = atom(i, 0, q, r); a1 = atom(i, 1, q, r)
    print("   (q,i,r)=%s : a0=%s=%.5f (bnd0 %.5f)  a1=%s=%.5f (bnd1 %.5f)"
          % ((q, i, r), a0, float(a0), math.exp(bound0(i, q, r)),
             a1, float(a1), math.exp(bound1(i, q, r))))
rep["spot"] = [[q, i, r, str(atom(i, 0, q, r)), math.exp(bound0(i, q, r)),
                str(atom(i, 1, q, r)), math.exp(bound1(i, q, r))] for (q, i, r) in
               [worst0[1], worst1[1]]]

with open(os.path.join(OUT, "step_bounds.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_bounds.json")
