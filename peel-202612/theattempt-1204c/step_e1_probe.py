"""step_e1_probe.py -- landscape of the t=1 (and t=0) certified bounds.

Wanted (q>=5, r>=6, i in slack):
  E0:  a(i,0) = prod_{j=1..r}(1-i/(q+j))                     < 1/3
  E1:  a(i,1) = i r/(q+r) * prod_{j=1..r-1}(1-i/(q+j))        < 1/3
Certified forms (all rational, from log(1-x) <= -x-x^2/2 and ln y >= 2(y-1)/(y+1)):
  E0:  X0(i,q,r) := i S1 + i^2 S2 /2  >  0    with  1/3 <= exp(-X0)  <=>  X0 >= ln 3
  E1:  X1(i,q,r) := i S1' + i^2 S2'/2  >  2(y-1)/(y+1),  y = 3 i r/(q+r)
       (E1 criterion: X1 > 2(y-1)/(y+1)  =>  a(i,1) < 1/3 ; rational)
Here S1 = H_{q+r}-H_q, S2 = sum_{j=1..r}(q+j)^-2, primes over j=1..r-1.
The scan reports the smallest margin over i in the slack range, per (q,r).
"""
import json, os, math
from fractions import Fraction
from math import comb

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1)
    hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def S1(q, r, shift=0):          # sum_{j=1..r-shift} 1/(q+j)
    return sum(Fraction(1, q + j) for j in range(1, r + 1 - shift))

def S2(q, r, shift=0):
    return sum(Fraction(1, (q + j) ** 2) for j in range(1, r + 1 - shift))

def X1(i, q, r):
    return i * S1(q, r, 1) + Fraction(i * i, 2) * S2(q, r, 1)

def rhs1(i, q, r):
    y = Fraction(3 * i * r, q + r)
    return 2 * (y - 1) / (y + 1)

def X0(i, q, r):
    return i * S1(q, r) + Fraction(i * i, 2) * S2(q, r)

LN3_UP = Fraction(10987, 10000)     # 1.0987 > ln 3

# ---------- E0: smallest X0 over i, per (q,r); compare with ln3
print("E0: min over i of X0  vs  ln3 =", float(LN3_UP))
bad0 = []
worst0 = (Fraction(10**9), None)
for q in range(5, 121):
    for r in range(6, 41):
        for i in slack(q):
            x = X0(i, q, r)
            if x < worst0[0]:
                worst0 = (x, (q, i, r))
            if x <= LN3_UP:
                bad0.append((q, i, r, float(x)))
print("   worst X0 = %.5f at (q,i,r)=%s ; #<=ln3:%d" % (float(worst0[0]), worst0[1], len(bad0)))
rep["E0"] = dict(worst=float(worst0[0]), arg=worst0[1], n_bad=len(bad0), bad=bad0[:5])

# ---------- E1: smallest margin  X1 - rhs1  over i, per (q,r)
print("\nE1: min over i of  X1 - 2(y-1)/(y+1)")
worst1 = (Fraction(10**9), None)
bad1 = []
per_r = {}
for r in range(6, 61):
    wr = (Fraction(10**9), None)
    for q in range(5, 201):
        for i in slack(q):
            m = X1(i, q, r) - rhs1(i, q, r)
            if m < wr[0]:
                wr = (m, (q, i))
            if m <= 0:
                bad1.append((q, i, r, float(m)))
    per_r[r] = (float(wr[0]), wr[1])
    if wr[0] < worst1[0]:
        worst1 = (wr[0], (wr[1][0], wr[1][1], r))
print("   worst margin = %.5f at (q,i,r)=%s ; violations: %d"
      % (float(worst1[0]), worst1[1], len(bad1)))
print("   per-r worst margin (first 20):")
for r in range(6, 26):
    print("     r=%2d margin %.5f at (q,i)=%s" % (r, per_r[r][0], per_r[r][1]))
rep["E1"] = dict(worst=float(worst1[0]), arg=worst1[1], n_bad=len(bad1),
                 bad=bad1[:5], per_r={k: v[0] for k, v in per_r.items()},
                 per_r_arg={k: v[1] for k, v in per_r.items()})

# ---------- E1: is the margin minimal at i = i_min ?  and monotone in r ?
print("\nE1: argmin-i position (is it i_min?) and monotone in r?")
notmin = []
notmono = []
prev = {}
for r in range(6, 61):
    for q in range(5, 121):
        ii = slack(q)
        vals = [(X1(i, q, r) - rhs1(i, q, r), i) for i in ii]
        mn = min(vals)
        if mn[1] != ii[0]:
            notmin.append((q, r, mn[1], ii[0]))
        if q in prev and r > 6 and mn[0] < prev[q] - 0:
            notmono.append((q, r, float(prev[q]), float(mn[0])))
        prev[q] = mn[0]
print("   argmin != i_min :", len(notmin), notmin[:6])
print("   margins not non-increasing in r :", len(notmono), notmono[:6])
rep["E1_struct"] = dict(notmin=notmin[:10], notmono=notmono[:10])

with open(os.path.join(OUT, "step_e1_probe.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_e1_probe.json")
